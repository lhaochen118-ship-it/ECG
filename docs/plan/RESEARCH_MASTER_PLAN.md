# MACHINE LEARNING RESEARCH MASTER PLAN V2.0 — EGC (Evidence-Gated Consolidation)

*Repository:* `lhaochen118-ship-it/ml` (`main@623241ff`) · *Ngày:* 11/12/2026 · *Thuật toán:* EGC v2.0 (engine chứng nhận ECL)


**Quy ước mức độ chắc chắn** (dùng xuyên suốt): **[ĐỊNH LÝ]** có chứng minh đầy đủ trong tài liệu · **[PHÁC THẢO]** có lập luận nhưng còn bước chưa chặt · **[CONJECTURE]** phỏng đoán toán học · **[GIẢ THUYẾT]** giả thuyết thực nghiệm có tiêu chí bác bỏ · **[SƠ BỘ]** kết quả prototype trên dữ liệu tổng hợp, 1–3 seed, *không* phải kết quả công bố · **[ĐÃ KIỂM CHỨNG]** sự kiện kiểm tra trực tiếp (repo, trang bài báo).

# 1. Executive Summary

**Bản này là gì.** Đây là lần thực hiện thứ hai của Master Prompt, sau phản hồi rằng lần thứ nhất "tư duy và đọc thông tin rất hẹp". Lần một (V1) chỉ khảo sát một nhánh: boosting và kiểm định anytime-valid. Kết quả là ECL (Evidence-Certified Learning), một thuật toán chứng nhận từng bước cấu trúc. V2 mở rộng khảo sát ra 9 mặt trận:

1. mô hình nền tảng dạng bảng (TFM) và in-context learning;
2. GBDT và baseline mạnh;
3. khám phá bằng LLM và tự động feature engineering;
4. overfitting do chọn lọc trong HPO và AI research agents;
5. suy luận anytime-valid;
6. lý thuyết tổng quát hóa (PAC-Bayes nén, ICL như suy luận Bayes, multi-index);
7. tổng quát hóa ngoài phân phối dạng bảng;
8. khoa học thần kinh về các hệ học bổ trợ (CLS);
9. ý tưởng từ vật lý, tiến hóa và kinh tế học.

Từ đó, V2 đặt lại bài toán từ nguyên lý nền tảng và chọn một thuật toán khác về bản chất.

**Vấn đề nền tảng được nhận diện.** Năm 2026, học máy dạng bảng tách thành hai cực.

- *Hệ bộ nhớ* là các predictor phi tham số hoặc in-context: TabPFN-2.5, TabICLv2 [R72, R73], kNN và kernel. Chúng dự đoán rất tốt trong vùng có dữ liệu. Nhưng chúng không có tri thức tường minh, ngoại suy kém, và cộng thêm thành phần cho chúng thì không có bảo đảm. Chẳng hạn, ensemble các TFM gặp "trần đa dạng" [R74].
- *Hệ cấu trúc* là mô hình cộng tính, mô hình ký hiệu và chương trình do LLM đề xuất. Chúng giải thích được và có thể ngoại suy. Nhưng chúng dễ chấp nhận cấu trúc giả, nhất là khi một quá trình tìm kiếm lặp lại chọn theo validation [R89, R91].

Chưa có nguyên tắc nào trả lời câu hỏi: *khi nào một quy luật nên được chuyển từ bộ nhớ sang cấu trúc?* Khoa học thần kinh đã đặt đúng câu hỏi này cho não. Lý thuyết Go-CLS [R69] cho thấy chỉ những ký ức *dự đoán được* mới nên được hợp nhất (consolidate) từ hồi hải mã sang vỏ não, và hợp nhất toàn bộ thì overfit vào nhiễu. Tuy vậy Go-CLS là mô hình khoa học tuyến tính, không phải thuật toán học máy, và cũng không nói cách *đo* khả năng dự đoán từ dữ liệu hữu hạn.

**Thuật toán đề xuất: EGC — Evidence-Gated Consolidation.** EGC gồm ba thành phần:

- **Hệ nhanh F (bộ nhớ).** Đây là một predictor in-context hoặc phi tham số, mô hình hóa *phần dư* của hệ chậm. Trong prototype, F là kernel ridge với cổng mới lạ. Trong kế hoạch đầy đủ, F là TabPFN-2.5 hoặc TabICLv2.
- **Hệ chậm G (tri thức đã hợp nhất).** G là tổng các khối inductive bias tường minh: hằng, tuyến tính, hình dạng đơn biến, tương tác cặp, và tùy chọn các chương trình do LLM đề xuất.
- **Cổng bằng chứng.** Một khối $h$ chỉ được chuyển vào G khi một e-process anytime-valid trên tập V chứng nhận rằng *hệ kép* cải thiện. Đây là engine chứng nhận của ECL-v1, được tái sử dụng.

Phát hiện toán học trung tâm như sau. Với bộ nhớ là một smoother tuyến tính $W$, việc hợp nhất $h$ chỉ đổi dự đoán của hệ kép một lượng $\Delta=h-W\,h(X_{\rm ctx})$. Đây là *phần của quy luật mà bộ nhớ chưa biểu diễn được*. Vì vậy cổng tự động không chứng nhận cấu trúc dư thừa (Mệnh đề 10). Với bộ nhớ là TFM, $\Delta$ được thay bằng hiệu của hai lần gọi in-context, nên vẫn tính được như hộp đen.

**Bảo đảm.** Các kết quả sau có chứng minh trong Mục 16:

- (i) **[ĐỊNH LÝ 6]** Xác suất chứng nhận sai bất kỳ bước hợp nhất nào không vượt α.
- (ii) **[HỆ QUẢ 2]** Với xác suất ≥ 1−α, EGC (fit trên S) không tệ hơn hệ chỉ-bộ-nhớ cùng loại. Nghĩa là thêm cấu trúc không bao giờ làm hại một TFM có ý nghĩa thống kê.
- (iii) **[MỆNH ĐỀ 10]** Một khối mà bộ nhớ tái tạo được chính xác thì không bao giờ được chứng nhận.
- (iv) **[MỆNH ĐỀ 11]** Cổng mới lạ không phá vỡ tính hợp lệ. Ngoài vùng dữ liệu, dự đoán chỉ còn dựa trên phần đã được chứng nhận.

**Bằng chứng sơ bộ [SƠ BỘ]** đến từ dữ liệu tổng hợp SYN-MIX (d=15), 3 seed, gồm năm quan sát:

- Ở σ=4 (khó dự đoán), cổng *không* hợp nhất gì, đúng như dự đoán của Go-CLS. EGC giữ bằng bộ nhớ (RMSE 1.660), tốt hơn HGB (1.770), ECL-v1 (2.023) và tốt hơn đường hợp nhất không cổng (1.949 so với 1.750 khi fit trên S).
- Ở n=2000, σ=1, EGC-refit tốt nhất trong vùng (0.609, so với HGB 0.635 và ECL-v1 0.640). Nhưng ECL-v1 ngoại suy tốt hơn (0.933 so với 1.058).
- Ở n=500, EGC kém (1.240 so với HGB 0.870). Nguyên nhân là bộ nhớ kernel yếu nên mốc so sánh yếu. Đây là kết quả âm quan trọng và là lý do kế hoạch chuyển F sang TFM.
- Dưới null, 0/30 lần hợp nhất sai.
- Số bước được chứng nhận giảm theo nhiễu (σ=0.5: 16–32 bước, σ=4: 0 bước).

**Đóng góp khoa học dự kiến.**

- (C1) Một nguyên lý học "bộ nhớ + cấu trúc + bằng chứng", nối in-context learning với học cấu trúc có bảo đảm.
- (C2) Một wrapper an toàn cho TFM: không bao giờ làm tệ hơn, cải thiện khi có cấu trúc thấp chiều.
- (C3) Một cổng chống overfitting cho khám phá bằng LLM.
- (C4) Một kiểm chứng định lượng các dự đoán của lý thuyết CLS (hợp nhất theo khả năng dự đoán, amnesia phân bậc) trên hệ học máy.

**Những gì chưa có.** Chưa có kết quả trên dữ liệu thật. Chưa tích hợp TFM. Chưa có phiên bản phân loại. Mệnh đề giảm tốc độ (Mệnh đề 9) mới là phác thảo. Kế hoạch 23 job trong 3 đợt (Mục 22–25) được thiết kế để có thể *bác bỏ* từng tuyên bố trên.

**Δ V1 → V2 tóm tắt.**

| Khía cạnh | V1 (ECL) | V2 (EGC) |
|:--|:--|:--|
| Khảo sát | Boosting, e-values, GAM, kernel | + TFM/ICL, LLM discovery, agent overfitting, OOD tabular, PAC-Bayes nén, CLS thần kinh, vật lý/tiến hóa |
| Câu hỏi trung tâm | Khi nào chấp nhận một bước cấu trúc? | Khi nào chuyển một quy luật từ *bộ nhớ* sang *cấu trúc*? |
| Mốc so sánh | Hằng số $f_0$ | Hệ chỉ-bộ-nhớ (có thể là SOTA TFM) |
| Ngoại suy | Không xử lý riêng | Cổng mới lạ: ngoài vùng chỉ tin cấu trúc đã chứng nhận |
| Vai trò ECL | Toàn bộ thuật toán | Engine chứng nhận (thành phần) |
| Thí nghiệm | 24 job, ECL vs GBDT | 23 job, EGC vs bộ nhớ/TFM, kiểm chứng dự đoán Go-CLS |

# 2. Repository Audit

**[ĐÃ KIỂM CHỨNG]** Repository `lhaochen118-ship-it/ML` được kiểm tra lại cho lần thực hiện này.

| Mục | Trạng thái |
|:--|:--|
| Nhánh mặc định | `main` @ `623241ff8e558a017bfc4336c097a94d9bffa9bb` (10/12/2026, "Initial commit") |
| Nội dung `main` | `README.md` với một dòng `# ML---Theory` |
| Nhánh khác | `claude/sharp-bardeen-af23tl` @ `92c317c` thêm `tong-quan-nghien-cuu-ML-NeurIPS.md` (294 dòng): tổng quan nhập môn, gợi ý hướng khả thi trên CPU |
| Mã nguồn, kết quả, giả thuyết | Không có |
| Quyền | Chỉ đọc (không push) |

**Hệ quả.** Repository không chứa thuật toán, thực nghiệm hay giả thuyết nào để kiểm chứng hoặc bác bỏ. Không có kết quả âm hay dương nào để kế thừa. Trạng thái nghiên cứu ban đầu thực chất là bản V1 (ECL) tạo trong cùng phiên, gửi kèm dưới dạng mã nguồn `code/ecl/` và các kết quả smoke của V1. Theo yêu cầu của prompt ("không coi repository trống là lý do giới hạn"), V2 xây nền tảng từ đầu. Mọi kết luận về kết quả đều đến từ prototype trong `code/`. Tài liệu tổng quan trong nhánh phụ được dùng như một danh sách kiểm tra các chủ đề nhập môn. Nó không phải nguồn khoa học.

# 3. Research Landscape

Bản đồ dưới đây được lập bằng tìm kiếm có chủ đích trên từng mặt trận. Các nguồn mới 2024–2026 đều được kiểm tra trên trang arXiv/DOI. Mỗi dòng nêu trạng thái hiện tại, câu hỏi còn mở, và vì sao nó liên quan đến lựa chọn thuật toán.

| Mặt trận | Trạng thái 12/2026 | Câu hỏi mở | Liên quan |
|:--|:--|:--|:--|
| TFM và in-context learning | TabPFN v2 (Nature 2025) [R03], TabPFN-2.5 [R72], TabICLv2 (ICML 2026) [R73] dẫn đầu TabArena [R02] ở dữ liệu nhỏ–vừa | Giới hạn ở d lớn, n lớn [R75]; ngoại suy; xung đột prior; không có tri thức tường minh | F của EGC; mốc so sánh mạnh |
| Kết hợp TFM với mô hình khác | PFN-Boost/LLM-Boost [R76], TFM-Retouche [R77], ensemble TFM [R74] | Ensemble TFM dư thừa (Q≈0.96), stacking hỏng calibration [R74]; sửa TFM dựa vào validation thường | Khoảng trống mà EGC lấp: kết hợp có bảo đảm |
| UQ cho TFM | Martingale posterior cho PFN [R78], TabMGP [R79] | Phân rã bất định cấu trúc vs bộ nhớ | Hướng D22 |
| Lý thuyết ICL | ICL như suy luận Bayes có cận tổng quát hóa [R80]; transformer như nhà thống kê [R81] | ICL có chọn mô hình, nhưng không học cấu trúc dùng lại được | Diễn giải F như posterior predictive |
| GBDT, baseline mạnh | GBDT vẫn mạnh ở dữ liệu trung bình [R01]; MLP/GBDT pre-tuned [R56] | Thiên vị chọn lọc khi tuning; không có bảo đảm | Baseline |
| LLM-driven discovery | FunSearch [R82], LLM-SR [R83], CAAFE [R84], LLM-FE [R85], LLM-GFE [R86], Statsformer [R87] | Quy tắc "giữ nếu CV tốt hơn" lặp lại nhiều lần trên cùng validation; tri thức rò rỉ từ tiền huấn luyện | I05, J2.5 |
| Overfitting do chọn lọc, agent | Overtuning trong HPO [R89]; AIRA agent [R90]; ladder và nén mô tả [R91]; reusable holdout [R14] | Bảo đảm cho tìm kiếm thích nghi dài | Engine chứng nhận; I14 |
| Anytime-valid inference | Betting CS [R17], e-values [R21, R22], online multiple testing [R18], ứng dụng cho cây/early stopping [R06, R07, R08] | Ứng dụng vào *học cấu trúc có bộ nhớ* chưa có | Lõi của cổng |
| Tổng quát hóa | PAC-Bayes nén không rỗng cho LLM [R92]; multi-index [R96]; grokking như hiệu quả mạch [R97] | Vì sao/khi nào cấu trúc thắng ghi nhớ | Mệnh đề 9, I23, I45 |
| OOD dạng bảng | Wild-Tab [R93]: ERM bền, phương pháp OOD không thắng ổn định; TableShift [R94]; dịch chuyển Y\|X [R95] | Phân vai nội suy/ngoại suy | Cổng mới lạ; J2.4 |
| Khoa học thần kinh CLS | CLS gốc [R70, R71]; Go-CLS [R69]; REMERGE [R110] | Từ lý thuyết sang thuật toán đo được khả năng dự đoán | Nguồn cảm hứng trung tâm |
| Vật lý, tiến hóa, kinh tế | RG, đối xứng [R106, R107]; hiệu ứng Baldwin; thị trường betting [R18] | — | Ý tưởng I26–I28; trực giác cho γ |

**Nhận xét tổng hợp.** Ba dòng chảy độc lập đang hội tụ về cùng một câu hỏi mà chưa nhìn thấy nhau:

- TFM cần thêm cấu trúc nhưng không có cách thêm an toàn.
- Khám phá bằng LLM sinh rất nhiều cấu trúc nhưng không có cổng thống kê.
- Khoa học thần kinh có lý thuyết về *khi nào* nên hợp nhất nhưng không có thuật toán.

EGC đặt mình ở giao điểm đó.

# 4. Literature Review

Mỗi công trình dưới đây được phân tích theo bảy câu hỏi của prompt: vấn đề, nguyên lý, giả định, điểm mạnh và giới hạn, thất bại, câu hỏi mở, cơ hội. Phần V1 về e-values, boosting và GAM vẫn đúng. Xem `RESEARCH_MASTER_PLAN.md` của V1; các tham chiếu [R01–R68] được giữ nguyên trong V2.

### 4.1 Mô hình nền tảng dạng bảng

**TabPFN v2 / TabPFN-2.5 [R03, R72].**

- *Vấn đề:* dự đoán tốt trên bảng nhỏ không cần tuning.
- *Nguyên lý:* transformer được tiền huấn luyện trên hàng triệu bộ dữ liệu sinh từ prior (SCM, cây ngẫu nhiên…) để xấp xỉ posterior predictive $p(y\mid x,D)$ bằng một lần forward. Đây là học Bayes khấu hao.
- *Giả định:* dữ liệu thật "trông giống" prior.
- *Điểm mạnh:* SOTA ở n nhỏ–vừa, nhanh, có phân phối dự đoán.
- *Giới hạn:* kích thước ngữ cảnh. Không có tham số học được trên dữ liệu đích nên không "tích lũy" tri thức. Ye et al. [R75] cho thấy hạn chế ở bài toán nhiều chiều, nhiều lớp, quy mô lớn, nới được bằng chia để trị ở test-time.
- *Thất bại:* xu hướng tuyến tính kéo dài ngoài miền và cấu trúc hiếm trong prior.
- *Câu hỏi mở:* làm sao sửa *có kiểm soát* khi dữ liệu mâu thuẫn prior?
- *Cơ hội:* dùng TFM làm hệ nhanh, phần sửa là cấu trúc có chứng nhận.

**TabICLv2 [R73].** Đây là TFM mở, nhanh và mở rộng được, công bố tại ICML 2026. Về vai trò trong EGC, nó tương đương TabPFN. Lý do nó quan trọng: giấy phép mở giúp tái lập (J2.0 thử cả hai).

**Ensemble TFM [R74].**

- *Phát hiện:* sáu TFM hiện đại rất dư thừa (Q-statistic trung bình 0.961). Ensemble tốt nhất chỉ thêm khoảng 0.18% accuracy so với TFM mạnh nhất, với chi phí gấp khoảng 253 lần. Stacking bằng logistic regression làm hỏng calibration.
- *Bài học cho EGC:* cộng thêm *mô hình cùng loại* gần như vô ích. Lợi ích phải đến từ *loại tri thức khác* (cấu trúc tường minh), và phải có cơ chế không làm hỏng mô hình gốc.

**PFN-Boost / LLM-Boost [R76].** Công trình kết hợp transformer (TFM hoặc LLM) với cây quyết định và cho thấy lợi ích trên nhiều cỡ mẫu. *Khác EGC:* boosting cộng thẳng, không có kiểm định. Thành phần thêm vào không được "khử" phần TFM đã biểu diễn.

**TFM-Retouche [R77].** Đây là adapter dư nhỏ trong *không gian đầu vào*, gắn vào TFM đóng băng mà không cần biết kiến trúc. Nó học hiệu chỉnh đầu vào khớp inductive bias của TFM, và *lùi về TFM gốc nếu validation không cải thiện*. Đây là prior art gần nhất về *mục tiêu* "không làm tệ TFM". *Khác biệt:* quyết định lùi về dựa trên so sánh validation điểm, không có bảo đảm xác suất. Phần sửa nằm trong không gian đầu vào, không phải tri thức đầu ra tường minh. Không có cổng mới lạ.

**Martingale posterior cho PFN [R78, R79].** Hai công trình này sinh dữ liệu tương lai từ PFN để có bất định trên tham số tổng hợp. Chúng gợi ý cách làm UQ phân rã cho EGC (D22).

### 4.2 Lý thuyết in-context learning

**Wakayama & Suzuki [R80].** Công trình chứng minh ICL là suy luận Bayes, với lý thuyết tổng quát hóa cho meta-learning. **Bai et al. [R81]** cho thấy transformer có thể thực hiện chọn thuật toán in-context. *Ý nghĩa cho EGC:* F xấp xỉ posterior predictive dưới prior tiền huấn luyện. Phần dư mà G cần học chính là sai lệch giữa prior và thế giới. Đây là cơ sở lý thuyết cho vai trò "G = sửa prior".

### 4.3 Khám phá cấu trúc bằng LLM và AFE

**FunSearch [R82], LLM-SR [R83].** LLM sinh chương trình, một bộ đánh giá chọn lọc, vòng tiến hóa lặp lại. Phương pháp mạnh khi bộ đánh giá *chính xác* (bài toán tổ hợp). Với dữ liệu nhiễu, bộ đánh giá là validation hữu hạn và trở thành nguồn overfitting.

**CAAFE [R84], LLM-FE [R85], LLM-GFE [R86].** LLM đề xuất đặc trưng hoặc chương trình đặc trưng, rồi giữ lại theo hiệu năng validation hay cross-validation, có thể lặp tiến hóa. *Giả định ẩn:* phép so sánh CV lặp nhiều lần vẫn đáng tin. *Câu hỏi mở:* bao nhiêu đặc trưng được giữ là nhờ may mắn?

**Statsformer [R87].** Công trình ánh xạ điểm đặc trưng do LLM sinh thành cơ chế tiêm prior cho nhiều learner, rồi dùng validation out-of-fold để trọng số hóa, sao cho prior xấu bị giảm trọng số. *Gần EGC về tinh thần* ("học khi nào tin prior"). Khác biệt: không có bảo đảm anytime, không có bộ nhớ.

**Matsukawa et al. [R88].** Công trình đưa ra kiểm định selective inference cho đặc trưng sinh bởi AFE dạng tìm kiếm cây, trong mô hình tuyến tính. Đây là bằng chứng rằng cộng đồng đã nhận ra vấn đề phát hiện sai trong AFE. Giới hạn: chỉ cho mô hình tuyến tính và một kiểu tìm kiếm.

### 4.4 Overfitting do chọn lọc và tìm kiếm thích nghi

**Overtuning [R89].** Công trình cho thấy tối ưu siêu tham số có thể overfit vào validation. **AIRA / MLE-bench [R90]:** hiệu năng của research agent phụ thuộc đồng thời vào chiến lược tìm kiếm, toán tử và phương pháp đánh giá.

**Bertran, Roth, Wu [R91].** Trên 8 bộ dữ liệu, các agent với prompt ngắn và phản hồi một bit vẫn tái lập và tìm được mô hình tốt. Khi overfitting validation được *cố ý gây ra* thì tái lập thất bại. Điều này ủng hộ lời giải thích bằng độ dài mô tả cho việc vì sao ML hướng benchmark hiếm khi overfit.

*Ý nghĩa:* bảo đảm phụ thuộc vào *lượng thông tin* rút ra từ validation. Engine của ECL (giao thức reuse, mức $\alpha/(A L^a)$) là một kế toán như vậy, nên EGC có thể làm cổng cho agent.

### 4.5 Ngoài phân phối dạng bảng

**Wild-Tab [R93].** Nhiều phương pháp OOD trong số 10 phương pháp thử tệ đi rõ trên dữ liệu chưa thấy. ERM đơn giản bền và cạnh tranh. **TableShift [R94], Liu et al. [R95]:** dịch chuyển Y|X phổ biến trong bảng thật. *Bài học:* không nên kỳ vọng phương pháp "huấn luyện bền vững" giải quyết OOD. Cách hứa hẹn hơn là *phân vai*: thành phần nào được phép ngoại suy và với bằng chứng gì.

### 4.6 Lý thuyết tổng quát hóa và cấu trúc

**PAC-Bayes nén [R92].** Cận không rỗng cho LLM nhờ mô tả mô hình ngắn. G của EGC (vài chục khối) có mô tả rất ngắn, nên cận nén là bảo đảm bổ sung không cần V (I45).

**Multi-index [R96].** Hàm phụ thuộc vài hướng ẩn. Độ khó học được quyết định bởi cấu trúc ("generative leap"). Đây là cơ sở cho khối PROJ (I22) và Mệnh đề 9.

**Grokking như hiệu quả mạch [R97].** Mạch tổng quát hóa thắng mạch ghi nhớ khi hiệu quả hơn ở lượng dữ liệu đủ lớn. Đây là *đúng câu chuyện bộ nhớ vs cấu trúc* nhưng ở mạng nơ-ron, không có cổng tường minh.

**Stone [R101].** Hồi quy cộng tính đạt tốc độ một chiều, $n^{-2s/(2s+1)}$, thay vì $n^{-2s/(2s+d)}$. Đây là nền của "giảm tốc độ nhờ hợp nhất".

### 4.7 Khoa học thần kinh: các hệ học bổ trợ

**McClelland, McNaughton, O'Reilly [R70].**

- *Vấn đề:* vì sao não có hai hệ.
- *Nguyên lý:* hồi hải mã học nhanh từng sự kiện; vỏ não học chậm cấu trúc thống kê qua phát lại xen kẽ, tránh can nhiễu thảm họa.
- *Cập nhật* [R71]: thêm vai trò của phát lại và tổng quát hóa.

**Go-CLS [R69].**

- *Vấn đề:* nếu vỏ não hợp nhất *mọi* ký ức, nó sẽ ghi nhớ cả phần không dự đoán được (nhiễu) và tổng quát hóa kém.
- *Nguyên lý:* mạng thầy–trò tuyến tính. Hệ thống tối ưu chỉ hợp nhất ở mức tối ưu hóa tổng quát hóa, phụ thuộc vào khả năng dự đoán (SNR) của môi trường.
- *Dự đoán:* amnesia phân bậc hoặc phẳng tùy khả năng dự đoán; overfitting kiểu double-descent khi hợp nhất toàn phần.
- *Giả định:* tuyến tính, SNR biết hoặc học được qua tín hiệu "khả năng dự đoán" mà bài báo không cài đặt cơ chế đo từ dữ liệu.
- *Câu hỏi mở:* não *đo* khả năng dự đoán thế nào?
- *Cơ hội:* e-process là một cách đo có bảo đảm: ký ức "dự đoán được" khi và chỉ khi có bằng chứng rằng chuyển nó vào cấu trúc làm giảm risk *trên dữ liệu chưa thấy*.

**REMERGE [R110].** Tổng quát hóa thông qua tương tác lặp của ký ức sự kiện. Đây là cơ sở cho ý tưởng replay (I16).

# 5. Fundamental Problem Analysis

Bảng dưới đây duyệt 20 vấn đề mà prompt liệt kê. Mỗi dòng tóm tắt nguyên nhân gốc, bản chất toán học, và điều EGC làm được hoặc không làm được. Ba vấn đề trung tâm được phân tích sâu sau bảng.

| # | Vấn đề | Nguyên nhân gốc | Bản chất toán học | EGC |
|:-|:------------|:------------------|:------------------|:------------------------|
| 1 | Dữ liệu nhỏ | Ước lượng phương sai lớn, chọn mô hình nhiễu | Risk ước lượng có sai số $O(n^{-1/2})$ so với khác biệt cần phát hiện | F=TFM mang prior; cổng chỉ thêm khi đủ bằng chứng. *Yếu khi F yếu* (smoke n=500) |
| 2 | Sample efficiency | Inductive bias không khớp | Tốc độ $n^{-2s/(2s+d)}$ | Hợp nhất cấu trúc thấp chiều → tốc độ thấp chiều (Mệnh đề 9) |
| 3 | Tổng quát hóa | Khoảng cách risk thực nghiệm–thật, chọn lọc | Thiên vị chọn lọc $\mathbb E\max$ | Cổng kiểm soát lỗi trên mọi quyết định cấu trúc |
| 4 | OOD | Thành phần nội suy bị dùng để ngoại suy | Kernel smoother hằng ngoài miền | Cổng mới lạ: ngoài miền chỉ G |
| 5 | Distribution shift | Giả định i.i.d. | Bảo đảm chỉ dưới P | Ngoài phạm vi; D17 (bất biến/trọng số) |
| 6 | Noise, outliers | Loss không bị chặn | Phương sai lớn của hiệu loss | Huber + clip (V1) |
| 7 | Chiều cao | Lời nguyền chiều | Mật độ kernel mất thông tin | Khối tọa độ + bộ nhớ TFM; cổng mới lạ yếu ở d lớn |
| 8 | Tương tác đặc trưng | Không gian tổ hợp | $\binom d2$ ứng viên | Khối PAIR từ top SHAPE; I46 |
| 9 | Thiếu dữ liệu | Pattern thiếu có thông tin | MNAR | Kế thừa khối cây/TFM xử lý NaN; chưa có cơ chế riêng |
| 10 | Bất định | Không mô hình hóa | — | Backlog D22 |
| 11 | Giải thích | Mô hình hộp đen | — | G tường minh; lesion chẩn đoán |
| 12 | Tính toán | Ma trận kernel $O(n^2)$ | — | Nyström/TFM (J2.8) |
| 13 | Data efficiency | Không tái dùng tri thức | — | G dùng lại được; I07 |
| 14 | Continual learning | Ghi đè tham số | Can nhiễu | Thiết kế CLS gốc; D25 |
| 15 | Catastrophic forgetting | Như trên | — | Như trên |
| 16 | Thích nghi cấu trúc | Inductive bias cố định | Chọn mô hình | Thư viện khối + bằng chứng |
| 17 | Suy luận, ngoại suy | Không có quy luật tường minh | — | G + cổng mới lạ |
| 18 | Phụ thuộc siêu tham số | Chọn bằng CV lặp | Overtuning [R89] | Chỉ α (và β, mặc định cố định) |
| 19 | Bias–variance | Độ phức tạp cố định trước | — | Độ phức tạp do bằng chứng quyết định (Mệnh đề 4, V1) |
| 20 | Approximation, optimization | Giới hạn lớp hàm, greedy | — | Bộ nhớ bù phần thư viện không biểu diễn được |

**P1 — Thế lưỡng nan bộ nhớ–cấu trúc (vấn đề trung tâm).**

- *Nguyên nhân gốc:* thuật toán hiện nay chọn *một* điểm trên phổ "ghi nhớ ↔ quy luật" trước khi thấy dữ liệu (TFM, kNN ở một đầu; GAM, ký hiệu ở đầu kia), hoặc trộn thụ động (stacking, boosting lên TFM).
- *Bản chất toán học:* cho $f=g+r$ với $g$ cấu trúc thấp chiều và $r$ phần còn lại. Bộ nhớ học $f$ với tốc độ của $d$ chiều. Mô hình cấu trúc học $g$ nhanh nhưng mắc thiên lệch $\|r\|$. Tối ưu là học $g$ bằng cấu trúc và $r$ bằng bộ nhớ. Nhưng phân rã $f=g+r$ không định danh được nếu không có tiêu chí.
- *Tiêu chí tự nhiên:* chỉ đưa vào $g$ phần mà (a) bộ nhớ chưa biểu diễn được và (b) có bằng chứng cải thiện risk trên dữ liệu mới.
- *Vì sao phương pháp hiện tại chưa giải quyết:* boosting lên TFM [R76] thiếu (a) và (b); TFM-Retouche [R77] thiếu (b) dạng có bảo đảm; Go-CLS [R69] có nguyên lý nhưng không có cách đo.
- *Giả định cần đổi:* "mô hình = một lớp hàm" thành "mô hình = hệ kép có giao thức chuyển tri thức".

**P2 — Overfitting do tìm kiếm thích nghi.**

- *Nguyên nhân:* cùng một validation được dùng để chọn trong số $K$ ứng viên, lặp $T$ lần. Thiên vị chọn lọc tăng như $\sqrt{\log(KT)/n_V}$ nếu không có cấu trúc. LLM làm $K,T$ tăng vọt.
- *Phương pháp hiện tại:* giả định ngầm $K,T$ nhỏ, hoặc dùng holdout một lần.
- *Hướng giải:* engine e-process với giao thức path/reuse, bảo đảm độc lập với *cách* sinh ứng viên.

**P3 — Ngoại suy của thành phần nội suy.**

- *Nguyên nhân:* kernel smoother (và TFM ở mức độ nào đó) trả về giá trị "gần nhất" ngoài miền, không có cơ chế "tôi không biết".
- *Bản chất:* $W(x)\not\to0$ khi $x$ rời miền nếu chuẩn hóa hàng.
- *Smoke [SƠ BỘ]:* độ lệch chuẩn đóng góp của bộ nhớ ngoài miền gần bằng trong miền (0.247 so với 0.254).
- *Hướng giải:* cổng mới lạ (I04). Hướng mạnh hơn: bộ nhớ Bayes có phương sai posterior, nơi đóng góp co về 0 theo phương sai.

# 6. Research Gaps

- **G1.** Chưa có phương pháp kết hợp TFM với cấu trúc tường minh có bảo đảm *không làm tệ TFM*. Cái có sẵn: PFN-Boost (không kiểm soát), TFM-Retouche (lùi về theo validation điểm).
- **G2.** Chưa có thuật toán học máy cài đặt nguyên lý Go-CLS "chỉ hợp nhất phần dự đoán được" với cơ chế *đo* khả năng dự đoán từ dữ liệu hữu hạn.
- **G3.** Kiểm định anytime-valid đã được dùng cho dừng sớm và chọn split cây [R06, R07], nhưng chưa cho *chuyển tri thức giữa hai hệ*. Ở đó hiệu ứng của một khối phụ thuộc vào bộ nhớ ($\Delta=h-Wh$).
- **G4.** Khám phá cấu trúc bằng LLM chưa có cổng thống kê độc lập với cách sinh ứng viên (chỉ có selective inference cho tuyến tính [R88]).
- **G5.** Chưa có cơ chế nguyên tắc để thành phần nội suy *tự rút lui* ngoài vùng dữ liệu trong khi thành phần cấu trúc tiếp tục.
- **G6.** Chưa có kiểm chứng định lượng các dự đoán CLS (amnesia phân bậc, overfit do hợp nhất toàn phần, gain cực đại ở n vừa) trên hệ học máy dạng bảng thực.
- **G7.** Chưa có đo lường "bao nhiêu phần dự đoán của TFM là quy luật có thể phát biểu" (G) và bao nhiêu là ghi nhớ (F).
- **G8.** Chưa có lý thuyết tốc độ cho hệ kép bộ nhớ + cấu trúc có cổng (Mệnh đề 9 chỉ là bước đầu).

# 7. First-Principles Insights

**Trả lời 8 câu hỏi khó của prompt (bản V2).**

1. *Vì sao tối ưu loss như hiện tại?* Tối ưu loss thực nghiệm là thay thế cho mục tiêu thật là risk trên dữ liệu chưa thấy. Sự thay thế hỏng khi quyết định *rời rạc* (thêm/không thêm cấu trúc) được đưa ra trên chính dữ liệu đã fit. EGC giữ tối ưu loss cho *đề xuất* (trên S), còn *quyết định* do kiểm định trên V đưa ra.
2. *Có cơ chế cập nhật tốt hơn tối ưu tham số?* Có, ít nhất ở mức cấu trúc. Tri thức được *chuyển* giữa hai biểu diễn (bộ nhớ → quy luật) theo bằng chứng. Hệ nhanh không cần tham số (in-context).
3. *Học không cần gradient?* F (TFM/kernel) không dùng gradient trên dữ liệu đích. Cổng dùng betting, không gradient. Gradient chỉ là cách sinh đề xuất, có thể thay bằng LLM.
4. *Tự phát hiện cấu trúc?* Có trong phạm vi thư viện khối. Bộ nhớ là "lưới an toàn" cho phần thư viện không biểu diễn được.
5. *Inductive bias thích nghi?* Bias của G được *chứng nhận* theo từng bài toán. Bias của F đến từ prior tiền huấn luyện. Tỉ lệ giữa chúng do bằng chứng quyết định.
6. *Học từ quan hệ thay vì điểm?* Bộ nhớ học từ quan hệ (tương tự giữa điểm). Cấu trúc học quy luật. EGC dùng cả hai.
7. *Cơ chế tự điều chỉnh dựa trên bằng chứng?* Đây chính là EGC.
8. *Giới hạn do cách định nghĩa bài toán?* Định nghĩa "học một hàm $f$ từ một lớp $\mathcal F$" che khuất câu hỏi *phần nào nên được biểu diễn tường minh*. Đổi định nghĩa thành "học một hệ kép và một giao thức chuyển" làm câu hỏi đó lộ ra.

**Các insight (dùng để thiết kế).**

- **Ins-1 (giá trị biên của cấu trúc phụ thuộc bộ nhớ).** Giá trị của một quy luật không phải là $R(f)-R(f+h)$ mà là $R(F\oplus G)-R(F'\oplus(G+h))$, trong đó bộ nhớ thích nghi lại. Với smoother tuyến tính, thay đổi là $(I-W)h$ trên dữ liệu và $h-W h(X_{\rm ctx})$ trên truy vấn.
- **Ins-2 (khả năng dự đoán = bằng chứng trên dữ liệu mới).** "Dự đoán được" theo nghĩa Go-CLS có thể được thao tác hóa thành "có e-value lớn trên V". Định nghĩa này không cần biết SNR.
- **Ins-3 (ngoại suy là đặc quyền của cấu trúc có bằng chứng).** Ngoài vùng dữ liệu, bộ nhớ không có thông tin. Chỉ thành phần đã chứng nhận nên được tin.
- **Ins-4 (mốc so sánh quyết định giá trị bảo đảm).** "Không tệ hơn hằng số" (V1) gần như vô nghĩa thực tế. "Không tệ hơn TFM" là bảo đảm có giá trị.
- **Ins-5 (đề xuất không cần hợp lệ, quyết định phải hợp lệ).** Tách vai cho phép dùng mọi nguồn đề xuất (gradient, cây, LLM, con người) mà không làm mất bảo đảm.
- **Ins-6 (γ như chi phí của tính cứng, trực giác Baldwin).** Đồng hóa một hành vi học được thành bẩm sinh có chi phí mất linh hoạt. $\gamma>0$ đòi hỏi quy luật phải trả "phí" cải thiện tối thiểu.

# 8. Scientific Discoveries

Các quan sát dưới đây là **[SƠ BỘ]** (prototype, dữ liệu tổng hợp, 1–3 seed). Mỗi quan sát kèm hệ quả thiết kế và job kiểm chứng.

- **Phát hiện 1: bộ nhớ kernel không co ngoài vùng.** Đóng góp của bộ nhớ có độ lệch chuẩn 0.247 ngoài miền so với 0.254 trong miền. Do đó EGC ngoại suy tệ hơn ECL-v1 (1.005 so với 0.639, 1 seed). → Thiết kế cổng mới lạ (I04). Sau cổng, ngoại suy còn 0.833–0.91 tùy β (1 seed), và 1.058 so với 1.135 khi không cổng (3 seed). Vẫn kém ECL-v1. → J1.4, J2.4.
- **Phát hiện 2: xếp hạng chỉ theo gain hệ kép chọn khối "bù cho bộ nhớ".** Với β=0, các khối đầu là PAIR(1,5), PAIR(4,3)… Với β≥0.5, LIN xuất hiện sớm (thành phần 3x₀ thật). Ngoại suy cải thiện 1.005 → 0.864. → Tham số β (H07, J1.6).
- **Phát hiện 3: cổng tự tắt khi khó dự đoán.** σ=4: 0 bước chứng nhận ở cả 3 seed, trong khi đường không cổng có 28–32 bước. Hệ có cổng tốt hơn hệ không cổng và tốt hơn HGB. Đây là phiên bản học máy của dự đoán Go-CLS (H05, H22).
- **Phát hiện 4: bảo đảm chỉ mạnh bằng mốc so sánh.** Ở n=500, bộ nhớ kernel có RMSE 1.408 (HGB 0.870). EGC chỉ chứng nhận ở 1/3 seed và vẫn tệ hơn HGB nhiều. Kết quả âm này dẫn đến quyết định đưa TFM làm F (J2.0) và hướng D20 (replay, active).
- **Phát hiện 5: giới hạn ở SNR cao không phải số bước tối đa.** Tăng max_steps 32 → 64 ở σ=0.5 cho kết quả giống hệt (0.719 / 1.008), vì checkpoint tốt nhất được chứng nhận vẫn là 16 hoặc 32. Giả thuyết thay thế (H24): bộ nhớ hấp thụ tín hiệu mà khối cấu trúc học hiệu quả hơn (ECL-v1 0.618 so với EGC 0.719).
- **Phát hiện 6 (lý thuyết): công thức $\Delta=h-Wh$.** Cổng tự động là một phép *khử phần trùng lặp* giữa cấu trúc và bộ nhớ. Mệnh đề 10: cấu trúc mà bộ nhớ tái tạo được chính xác không bao giờ được chứng nhận. Đây là cơ chế mà các phương pháp boosting-lên-TFM không có.

# 9. Research Ideas

Có 50 ý tưởng theo 5 hướng A–E của prompt. Chúng đến từ học máy, thống kê, khoa học thần kinh, vật lý, sinh học tiến hóa và kinh tế học. Bảng tóm tắt nằm dưới đây. Mỗi ý tưởng có đủ 12 trường (vấn đề, động cơ, trực giác toán học, cơ chế, khác biệt prior art, lợi ích, thất bại, khả thi, kiểm chứng, chi phí, tiềm năng) trong **Phụ lục A** và `RESEARCH_IDEAS.md`. Ý tưởng được chọn là **I01 (EGC)**. Ba hướng đột phá dự phòng nằm ở Mục 28.

| ID | Hướng | Ý tưởng | Tiềm năng |
|:--|:-:|:------------------------------------------|:-----------------|
| I01 | E | EGC – Evidence-Gated Consolidation (thuật toán được chọn) | Cao: một nguyên lý chung 'bộ nhớ + cấu trúc + bằng chứng' nối học in-context với học cấu trúc. |
| I02 | A | ECL-v1 làm engine chứng nhận | Trung bình (là nền). |
| I03 | A | Sửa xung đột prior của TFM có chứng nhận | Cao (thực tiễn). |
| I04 | D | Cổng mới lạ của bộ nhớ (hippocampal novelty) | Trung bình. |
| I05 | E | Học chương trình do LLM đề xuất qua cổng chứng nhận | Cao nếu J2.5 thành công. |
| I06 | A | UQ bằng martingale posterior cho hệ kép | Trung bình. |
| I07 | E | Học liên tục có cổng bằng chứng | Cao. |
| I08 | C | Cổng phát hiện đối xứng | Trung bình. |
| I09 | A | Bộ nhớ kernel trong không gian thứ hạng | Thấp–trung bình. |
| I10 | C | Học biểu diễn theo V-information | Trung bình. |
| I11 | B | RWK: học kernel nhân chứng (từ V1) | Trung bình. |
| I12 | A | Tổ hợp TFM có chứng nhận | Thấp–trung bình. |
| I13 | A | Chọn ngữ cảnh cho TFM như truy hồi có chứng nhận | Trung bình. |
| I14 | E | Ngân sách độ dài mô tả cho tìm kiếm của agent | Trung bình–cao. |
| I15 | C | Switching tiền định (prequential) giữa bộ nhớ và cấu trúc | Trung bình. |
| I16 | D | Hợp nhất qua replay (giấc ngủ) | Trung bình. |
| I17 | D | Hợp nhất từng phần tối ưu theo khả năng dự đoán | Trung bình–cao (khoa học). |
| I18 | B | Đường cong lesion như công cụ chẩn đoán | Trung bình. |
| I19 | C | Hợp đồng ngoại suy: cấu trúc ngoại suy, bộ nhớ nội suy | Trung bình–cao. |
| I20 | A | Feature engineering có chứng nhận | Trung bình. |
| I21 | B | So sánh e-process vs selective inference cho AFE | Thấp–trung bình. |
| I22 | C | Phép chiếu multi-index có chứng nhận | Trung bình. |
| I23 | B | Hợp nhất trễ kiểu grokking | Trung bình. |
| I24 | C | Mã hai phần MDL: chi phí bộ nhớ vs chi phí cấu trúc | Trung bình. |
| I25 | D | Phân tầng phần dư kiểu predictive coding | Thấp–trung bình. |
| I26 | D | Thô hóa kiểu nhóm tái chuẩn hóa (RG) | Thấp. |
| I27 | D | Hiệu ứng Baldwin: đồng hóa di truyền của hành vi học được | Thấp. |
| I28 | D | Thị trường giả thuyết theo của cải (betting) | Trung bình. |
| I29 | D | Cải tiến chính sách an toàn (control) | Trung bình. |
| I30 | D | Chọn lọc dòng vô tính + dung nạp (miễn dịch) | Thấp. |
| I31 | C | Cổng bất biến nhân quả (đa môi trường) | Trung bình–cao. |
| I32 | A | Chứng nhận dưới dịch chuyển hiệp biến | Trung bình. |
| I33 | A | Chứng nhận chủ động (active) | Trung bình. |
| I34 | A | Conformal cho hệ kép | Trung bình. |
| I35 | E | Chưng cất TFM thành cấu trúc có chứng nhận | Trung bình. |
| I36 | B | Định giá dữ liệu theo bằng chứng hợp nhất | Thấp. |
| I37 | D | Quên có chọn lọc: nén bộ nhớ sau hợp nhất | Trung bình. |
| I38 | A | EGC phân loại (bộ nhớ trên logit) | Trung bình. |
| I39 | D | Bộ nhớ Hopfield/fast-weights | Trung bình. |
| I40 | E | Hợp nhất metric: G định hình kernel của F | Trung bình. |
| I41 | D | Hợp nhất đa thang thời gian | Thấp. |
| I42 | E | Giải hợp nhất khi bằng chứng đảo chiều (drift) | Trung bình. |
| I43 | B | Ước lượng trần nhiễu để biết khi nào dừng | Thấp–trung bình. |
| I44 | B | Kiểm toán tuyên bố SOTA bằng e-values | Trung bình. |
| I45 | C | Cận PAC-Bayes nén cho cấu trúc đã hợp nhất | Trung bình. |
| I46 | E | Bộ nhớ như máy dò tương tác | Trung bình. |
| I47 | E | Dữ liệu rất nhỏ: TFM + prior LLM qua cổng | Trung bình. |
| I48 | C | Đường cong học đơn điệu nhờ hợp nhất có cổng | Trung bình. |
| I49 | D | Khối ràng buộc thứ nguyên (vật lý) | Trung bình. |
| I50 | B | Hợp nhất toàn phần không cổng như đối chứng khoa học | Cao (bằng chứng khoa học). |

# 10. Scientific Hypotheses

Có 24 giả thuyết kiểm chứng được, chia theo loại: theory-check, mechanism, performance, ablation, interpretability, engineering, diagnostic. Mỗi giả thuyết có tiêu chí ủng hộ và bác bỏ đặt trước. Trạng thái "sơ bộ" lấy từ smoke (Phụ lục B).

| ID | Giả thuyết | Trạng thái | Job |
|:--|:----------------------------------------------------|:--------------|:------|
| H01 | E-process mixture-betting giữ sai số loại I anytime ≤ α dưới null xấu nhất (E[Z]=0, Z ≥ −1). | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.1 |
| H02 | Đầu-cuối: tỉ lệ lần chạy EGC có ≥ 1 đoạn hợp nhất được chứng nhận nhưng không giảm risk hệ kép (đo trên N_pop) ≤ α. | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.2, J3.1 |
| H03 | Khi bộ nhớ đã biểu diễn được tín hiệu (SYN-REDUND), các khối dư thừa không được chứng nhận quá α. | chưa kiểm chứng | J1.2, J3.1 |
| H04 | EGC không bao giờ tệ hơn hệ chỉ-bộ-nhớ có ý nghĩa (Hệ quả 2), trên dữ liệu thật. | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.5, J3.2 |
| H05 | Lượng hợp nhất (số bước được chứng nhận) giảm đơn điệu khi khả năng dự đoán giảm (σ tăng). | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.3 |
| H06 | Gain của EGC so với bộ nhớ thuần đạt cực đại ở n vừa (không đơn điệu theo n). | sơ bộ lẫn lộn | J2.3 |
| H07 | Xếp hạng pha trộn (β=0.5) cải thiện ngoại suy so với chỉ gain hệ kép (β=0), không thiệt trong vùng. | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.6 |
| H08 | Cổng mới lạ giảm sai số ngoại suy mà không làm tệ trong vùng. | sơ bộ lẫn lộn | J1.4 |
| H09 | Trên dịch chuyển thật, EGC có khoảng OOD nhỏ hơn bộ nhớ thuần. | chưa kiểm chứng | J2.4 |
| H10 | EGC (bộ nhớ kernel) không tệ hơn HGB mặc định > 10% trên đa số bộ nhỏ–vừa. | sơ bộ lẫn lộn | J1.5 |
| H11 | Tổn hại khi cắt bỏ bộ nhớ (lesion) giảm khi lượng hợp nhất tăng (amnesia phân bậc). | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.3, J1.7, J3.6 |
| H12 | EGC-TFM không bao giờ tệ hơn TFM có ý nghĩa và cải thiện ≥ 20% bộ. | chưa kiểm chứng | J2.0, J2.1, J3.2 |
| H13 | Cải thiện của EGC-TFM tập trung ở bộ có thành phần thấp chiều mạnh hoặc có miền test lệch. | chưa kiểm chứng | J2.1, J3.2 |
| H14 | Mỗi thành phần (cổng, cross-fit trung thực, β, cổng mới lạ, refit) có đóng góp không âm. | chưa kiểm chứng | J2.2 |
| H15 | Lõi G ổn định hơn bộ nhớ giữa các môi trường. | chưa kiểm chứng | J2.4 |
| H16 | Khối do LLM đề xuất tăng số bước được chứng nhận trên bộ có tên cột có nghĩa. | chưa kiểm chứng | J2.5 |
| H17 | Không cổng, khối LLM tạo khoảng test−validation lớn hơn có cổng. | chưa kiểm chứng | J2.5 |
| H18 | EGC phân loại ≥ bộ nhớ thuần về log-loss. | chưa kiểm chứng | J2.6 |
| H19 | Khối được chứng nhận tương ứng thành phần thật (precision ≥ 0.9). | chưa kiểm chứng | J2.7 |
| H20 | Chi phí khả thi đến n=20000 (Nyström hoặc TFM). | chưa kiểm chứng | J2.8 |
| H21 | Với f = thành phần cộng tính thấp chiều + nhiễu, sai số EGC giảm theo n với độ dốc ít phụ thuộc d hơn bộ nhớ thuần (Mệnh đề 9). | chưa kiểm chứng | J2.3, J3.5 |
| H22 | Ở SNR thấp, hợp nhất toàn phần không cổng tệ hơn hợp nhất có cổng (dự đoán overfit của Go-CLS). | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.3, J3.6 |
| H23 | Refit trên S∪V cải thiện so với mô hình chỉ fit trên S mà không đảo ngược thứ tự so với baseline. | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J1.4 |
| H24 | Ở SNR cao, giới hạn của EGC kernel không phải số bước tối đa mà là việc bộ nhớ hấp thụ tín hiệu mà khối cấu trúc học hiệu quả hơn. | sơ bộ ủng hộ (cỡ mẫu nhỏ) | J2.2 |

**Tiêu chí chi tiết.**

**H01.** *Ủng hộ:* Tỉ lệ bác bỏ ≤ α + 3·SE trên mọi bộ sinh null. *Bác bỏ:* Bất kỳ bộ sinh nào vượt. *Học được:* Lỗi cài đặt nếu bác bỏ. *Bằng chứng hiện có:* V1 tests: 0.024 / 0.011 / 0.000 / 0.016 tại α=0.05; power 0.994.

**H02.** *Ủng hộ:* ≤ α + 3·SE trên ≥ 200 lần chạy null. *Bác bỏ:* > α + 3·SE. *Học được:* Rò rỉ S→V hoặc H0 sai cho hệ kép. *Bằng chứng hiện có:* Smoke E3: 0/30 null (n=500) dù đường đi không cổng có trung vị 14.5 bước.

**H03.** *Ủng hộ:* false_consolidation ≤ α + 3·SE. *Bác bỏ:* Vượt. *Học được:* Δ = h − W h có thực sự loại phần trùng lặp không.

**H04.** *Ủng hộ:* 0 trường hợp tệ hơn có ý nghĩa. *Bác bỏ:* ≥ 1 trường hợp. *Học được:* Bảo đảm lý thuyết có chuyển sang refit thực tế không. *Bằng chứng hiện có:* Smoke tổng hợp: EGC(S) ≤ memory ở mọi cấu hình; σ=4: EGC-refit = memory (0 bước chứng nhận).

**H05.** *Ủng hộ:* Đơn điệu qua 3 mức σ, 5 seed. *Bác bỏ:* Không đơn điệu. *Học được:* Cổng có thực sự đo khả năng dự đoán (dự đoán Go-CLS). *Bằng chứng hiện có:* Smoke: σ=0.5 → 16/32/16 bước; σ=4 → 0/0/0 bước (n=1000, 3 seed).

**H06.** *Ủng hộ:* Cực đại nội tại trong {300, 1000, 5000}. *Bác bỏ:* Đơn điệu. *Học được:* Vùng n nào nên dùng. *Bằng chứng hiện có:* Smoke: gain tương đối n=500: 12% (chỉ 1/3 seed có chứng nhận); n=2000: 48%. Chưa có n lớn.

**H07.** *Ủng hộ:* Ngoại suy tốt hơn ≥ 10%, trong vùng không tệ hơn 2%. *Bác bỏ:* Không cải thiện. *Học được:* Gain hệ kép đơn thuần có thiên vị khối 'bù cho bộ nhớ' không. *Bằng chứng hiện có:* 1 seed (n=2000): β=0 → 0.588 / 1.005; β=0.5 → 0.606 / 0.864 (trong vùng / ngoại suy, không cổng mới lạ).

**H08.** *Ủng hộ:* ≥ 10% ngoại suy, ≤ 2% trong vùng. *Bác bỏ:* Ngược lại. *Học được:* Bộ nhớ có cần biết 'mình không biết'. *Bằng chứng hiện có:* Smoke n=2000, 3 seed: có/không cổng 0.609 / 0.647 (trong vùng), 1.058 / 1.135 (ngoại suy) — cải thiện 7%, dưới ngưỡng 10%.

**H09.** *Ủng hộ:* ≥ 3/4 bộ. *Bác bỏ:* ≤ 1/4. *Học được:* Phân vai nội suy/ngoại suy có giá trị thực tế.

**H10.** *Ủng hộ:* ≥ 4/6. *Bác bỏ:* ≤ 2/6. *Học được:* Bộ nhớ kernel có đủ làm nền không, hay bắt buộc TFM. *Bằng chứng hiện có:* Tổng hợp: n=2000 EGC-refit 0.609 vs HGB 0.635 (tốt hơn); n=500 1.240 vs 0.870 (tệ hơn 43%); σ=0.5 0.719 vs 0.653.

**H11.** *Ủng hộ:* Tổn hại giảm theo k ở σ thấp; lớn và phẳng ở σ cao. *Bác bỏ:* Không có cấu trúc. *Học được:* Diễn giải CLS cho mô hình học máy. *Bằng chứng hiện có:* Smoke: σ=0.5 lesion 0.866 vs đầy đủ 0.719 (+20%); σ=4 (0 bước) lesion 2.185 vs 1.660 (+32%).

**H12.** *Ủng hộ:* 0 thua có ý nghĩa; ≥ 20% thắng. *Bác bỏ:* Có thua, hoặc < 5% thắng. *Học được:* Giá trị thực tiễn khi nền là SOTA.

**H13.** *Ủng hộ:* Tương quan dương giữa gain và R² của mô hình cộng tính. *Bác bỏ:* Không tương quan. *Học được:* Khi nào nên dùng.

**H14.** *Ủng hộ:* Không biến thể nào thắng mặc định có ý nghĩa. *Bác bỏ:* Có. *Học được:* Đơn giản hóa.

**H15.** *Ủng hộ:* Sai khác dự đoán G giữa môi trường < bộ nhớ. *Bác bỏ:* Ngược lại. *Học được:* G có phải 'quy luật' không.

**H16.** *Ủng hộ:* ≥ 1 khối LLM được chứng nhận trên ≥ 3/6. *Bác bỏ:* 0. *Học được:* Prior ngữ nghĩa có ích dưới cổng.

**H17.** *Ủng hộ:* Khoảng lớn hơn có ý nghĩa. *Bác bỏ:* Không khác. *Học được:* Cổng chống overfitting tìm kiếm.

**H18.** *Ủng hộ:* 6/6 không thua. *Bác bỏ:* Thua. *Học được:* Mở rộng.

**H19.** *Ủng hộ:* ≥ 0.9. *Bác bỏ:* < 0.7. *Học được:* G có ý nghĩa khoa học. *Bằng chứng hiện có:* Smoke: khối đầu tiên thường là PAIR(3,4) và LIN — khớp thành phần sin(2π x3 x4) và 3x0.

**H20.** *Ủng hộ:* < 30 phút. *Bác bỏ:* Không chạy. *Học được:* Phạm vi áp dụng. *Bằng chứng hiện có:* Smoke: 3 s (n=500), 10 s (n=2000) trên 2 lõi CPU.

**H21.** *Ủng hộ:* Độ dốc khác có ý nghĩa giữa d=5 và d=20 cho bộ nhớ, không cho EGC. *Bác bỏ:* Không khác. *Học được:* Lý thuyết 'giảm tốc độ' có hiện ra ở n hữu hạn không.

**H22.** *Ủng hộ:* EGC < EGC-path về RMSE ở σ=4. *Bác bỏ:* Không khác hoặc ngược. *Học được:* Cổng là thành phần cần thiết. *Bằng chứng hiện có:* Smoke σ=4: EGC(S) 1.750 vs EGC-path 1.949; EGC-refit 1.660 vs HGB 1.770, ECL-v1 2.023 (n=1000, 3 seed).

**H23.** *Ủng hộ:* Refit tốt hơn ở ≥ 80% cấu hình. *Bác bỏ:* < 50%. *Học được:* Giá của tách V có lấy lại được không. *Bằng chứng hiện có:* Smoke: refit tốt hơn S-only ở mọi cấu hình có ≥ 1 bước chứng nhận.

**H24.** *Ủng hộ:* Tăng max_steps không đổi kết quả; giảm cường độ bộ nhớ (λ lớn hơn) cải thiện. *Bác bỏ:* Tăng max_steps cải thiện. *Học được:* Thiết kế bộ nhớ (độ trơn) là đòn bẩy chính. *Bằng chứng hiện có:* Theo dõi σ=0.5: max_steps 32 → 64 cho kết quả giống hệt (0.719 / 1.008) vì checkpoint được chứng nhận vẫn là 16/32/16. Phần 'giảm cường độ bộ nhớ' chưa kiểm tra.


# 11. Novelty Analysis

## 11.1 Công trình gần nhất theo *cơ chế*

| Công trình | Cơ chế | Giống EGC | Khác EGC |
|:--|:--|:--|:--|
| PFN-Boost / LLM-Boost [R76] | Boosting cây lên trên dự đoán transformer | Hệ kép "transformer + cấu trúc" | Không có kiểm định. Cây fit phần dư của transformer nhưng *không khử* phần transformer tái tạo được khi ngữ cảnh thay đổi. Không bảo đảm không tệ hơn |
| TFM-Retouche [R77] | Adapter dư trong không gian đầu vào của TFM đóng băng; lùi về TFM nếu validation không cải thiện | Mục tiêu "không làm tệ TFM" | Lùi về theo so sánh điểm, không có xác suất lỗi. Sửa đầu vào, không tạo tri thức tường minh. Không có cổng mới lạ |
| Test-time training cho TabPFN | Tinh chỉnh TFM trên dữ liệu đích | Thích nghi TFM | Thay đổi tham số, không có cấu trúc, không có bảo đảm |
| Go-CLS [R69] | Mạng thầy–trò tuyến tính; hợp nhất tối ưu theo SNR | Nguyên lý "chỉ hợp nhất phần dự đoán được" | Mô hình khoa học, không phải thuật toán. Không đo khả năng dự đoán từ dữ liệu. Chỉ tuyến tính |
| Statsformer [R87] | Prior LLM được tiêm vào learner, trọng số theo OOF | "Học khi nào tin prior" | Không bộ nhớ, không bảo đảm anytime |
| CAAFE / LLM-FE [R84, R85] | LLM đề xuất đặc trưng, giữ theo CV | Đề xuất cấu trúc từ nguồn ngoài | Quy tắc giữ không có kiểm soát lỗi |
| Matsukawa et al. [R88] | Selective inference cho đặc trưng AFE | Kiểm soát phát hiện sai trong AFE | Chỉ mô hình tuyến tính; không bộ nhớ |
| ECL-v1 (V1 của chính dự án) | Chứng nhận từng đoạn boosting so với hằng số | Engine chứng nhận | Không có bộ nhớ, mốc so sánh yếu, không có Δ = h − Wh |
| ScoreStop [R06], Amoukou et al. [R07] | Dừng sớm bằng score test; chọn split cây online bằng anytime-valid | Dùng kiểm định cho quyết định cấu trúc | Một hệ đơn, không chuyển tri thức giữa hai hệ |
| GA²M/EBM [R41] + kNN residual | Mô hình cộng tính rồi kNN trên phần dư | Hệ kép cấu trúc + bộ nhớ | Thứ tự ngược (cấu trúc trước, bộ nhớ sau). Không có cổng. Cấu trúc không biết bộ nhớ sẽ bù phần nào |
| Hồi quy bán tham số / partially linear | $y=x^\top\beta+g(z)$ với $g$ phi tham số | Phân rã tham số + phi tham số | Phân rã cố định trước, không học cấu trúc, không có cổng |

## 11.2 EGC có phải trường hợp đặc biệt của phương pháp đã có?

- **Với F ≡ 0 (không bộ nhớ):** EGC rút về ECL-v1. Đây là trường hợp đặc biệt *của EGC*, không ngược lại.
- **Với cổng luôn mở (α = 1) và β = 1:** EGC là boosting cấu trúc với bộ nhớ trên phần dư, gần PFN-Boost đảo vai. Thí nghiệm J1.3 và J2.2 dùng chính trường hợp này làm đối chứng ("EGC-path").
- **Với bộ nhớ là smoother tuyến tính, G tuyến tính, không cổng:** dự đoán hệ kép là $u=G+W(y-G)$, tương đương một ước lượng bán tham số kiểu Robinson nếu G được ước lượng trên phần dư đã khử theo $W$. Đóng góp mới *không* nằm ở dạng dự đoán mà ở **(i)** quy tắc chọn cấu trúc theo Δ và bằng chứng, **(ii)** bảo đảm so với hệ chỉ-bộ-nhớ, và **(iii)** cổng mới lạ.
- **Tương đương toán học cần thừa nhận:** nếu chỉ nhìn dự đoán cuối cùng, mọi hệ kép là một predictor cộng tính. Tính mới nằm ở *giao thức chuyển* và *bảo đảm*, không ở lớp hàm.

## 11.3 Phản biện kiểu reviewer khó tính

1. *"Đây chỉ là stacking/boosting với một kiểm định."* Không hoàn toàn. Đại lượng kiểm định là gain của hệ kép sau khi bộ nhớ thích nghi lại (Δ = h − Wh). Nó khác gain của h trên phần dư cố định. Mệnh đề 10 chỉ ra hệ quả mà boosting không có. *Thí nghiệm phản biện:* J1.2 (SYN-REDUND) và J2.2 (biến thể dùng gain phần dư cố định).
2. *"Liên hệ Go-CLS chỉ là ẩn dụ."* Đúng một phần. J3.6 kiểm tra định lượng trên chính mô hình thầy–trò tuyến tính của Go-CLS. Nếu G1b FAIL, khung Go-CLS bị bỏ khỏi tuyên bố.
3. *"Bảo đảm chỉ cho mô hình fit trên S; người dùng sẽ dùng bản refit."* Đúng. Bảo đảm của refit là [GIẢ THUYẾT] H23 và được nêu rõ trong Mục 29.
4. *"Ở n nhỏ phương pháp kém."* Đúng [SƠ BỘ]. Đây là giới hạn được báo cáo, và D20 nhắm vào nó.
5. *"Lợi ích có thể chỉ đến từ refit trên S∪V."* J2.2 có biến thể no_refit, và baseline luôn được fit trên toàn bộ dữ liệu huấn luyện.
6. *"Cổng mới lạ là heuristic."* Đúng, nó là thiết kế, không phải định lý tối ưu. Định lý chỉ nói nó không phá vỡ tính hợp lệ (Mệnh đề 11). Hiệu quả được kiểm định ở J1.4.

# 12. Candidate Algorithm Comparison

Trọng số theo prompt: Tính mới 20%, Chiều sâu lý thuyết 20%, Tầm quan trọng 15%, Tiềm năng thực nghiệm 15%, Khả năng tổng quát hóa 10%, Khả thi 10%, Mở hướng mới 10%. Điểm 1–5 do tác giả chấm sau đối chiếu prior art. Đây là đánh giá có chủ quan, nêu kèm lý do.

| # | Ứng viên | Mới | Lý thuyết | Quan trọng | Thực nghiệm | Tổng quát | Khả thi | Mở hướng | **Tổng** |
|:-|:----------------------------------------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | **EGC – Evidence-Gated Consolidation (I01)** | 4 | 4 | 5 | 4 | 4 | 4 | 5 | **4.25** |
| 2 | ECL-v1 (I02) | 3 | 4 | 3 | 3 | 3 | 5 | 3 | 3.40 |
| 3 | Sửa xung đột prior TFM có chứng nhận (I03) | 3 | 3 | 4 | 4 | 3 | 4 | 3 | 3.40 |
| 4 | Học chương trình LLM qua cổng (I05) | 4 | 3 | 4 | 3 | 3 | 3 | 4 | 3.45 |
| 5 | Martingale-posterior UQ cho hệ kép (I06) | 3 | 4 | 3 | 2 | 3 | 3 | 3 | 3.05 |
| 6 | Học liên tục có cổng bằng chứng (I07) | 4 | 4 | 4 | 3 | 3 | 3 | 4 | 3.65 |
| 7 | Cổng phát hiện đối xứng (I08) | 4 | 4 | 3 | 2 | 3 | 2 | 3 | 3.15 |
| 8 | RWK – kernel nhân chứng (I11) | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 3.40 |
| 9 | Switching tiền định giữa bộ nhớ và cấu trúc (I15) | 3 | 4 | 3 | 3 | 3 | 4 | 3 | 3.30 |
| 10 | Bộ nhớ trong không gian thứ hạng (I09) | 2 | 2 | 2 | 3 | 3 | 5 | 2 | 2.55 |

**Lý do các điểm chính.**

- EGC đạt 5 ở "Quan trọng" vì G1 (an toàn cho TFM) là nhu cầu thực tế lớn nhất trong học máy dạng bảng hiện nay. Nó đạt 5 ở "Mở hướng" vì một khung chung chứa I03, I05, I07, I19 như trường hợp con.
- EGC chỉ đạt 4 (không phải 5) ở "Mới" vì dạng dự đoán $G+W(y-G)$ có tiền lệ bán tham số. Cái mới là giao thức và bảo đảm (11.2).
- I07 (học liên tục) có tiềm năng cao nhưng cần chính EGC làm nền, nên được xếp làm hướng mở rộng (D25).
- I05 bị hạn chế bởi rủi ro rò rỉ tri thức của LLM và chi phí API. Nó được giữ làm job tùy chọn J2.5.

# 13. Selected Research Direction

**Lựa chọn:** EGC là thuật toán chính. Engine chứng nhận là ECL-v1 (giữ nguyên Định lý 1–5). Có ba hướng đột phá dự phòng (Mục 28):

- **B1:** EGC liên tục (I07 + I42), tức hợp nhất và giải hợp nhất theo bằng chứng trên luồng dữ liệu.
- **B2:** Khám phá khoa học có cổng: LLM/ký hiệu đề xuất, EGC chứng nhận (I05 + I49).
- **B3:** Lý thuyết hệ kép: tốc độ, PAC-Bayes nén cho G, và quy tắc hợp nhất tối ưu (I17 + I45 + Mệnh đề 9).

**Vì sao không giữ ECL-v1 làm thuật toán chính.** Có bốn lý do:

- (i) Mốc so sánh hằng số làm bảo đảm ít giá trị thực tế (Ins-4).
- (ii) Khảo sát rộng cho thấy TFM đã thay đổi cục diện. Mọi thuật toán dạng bảng mới phải trả lời "so với TFM thì sao".
- (iii) ECL-v1 không có cơ chế cho P1 và P3.
- (iv) ECL-v1 vẫn sống tiếp như thành phần, nên không mất đầu tư lý thuyết.

**Vì sao không chọn "boosting lên TFM" đơn giản.** Prior art đã có (PFN-Boost). Thêm kiểm định một cách máy móc lên gain phần dư cố định bỏ qua Ins-1: bộ nhớ thích nghi lại, nên gain thật là $\Delta=h-Wh$. Mệnh đề 10 và J1.2 (SYN-REDUND) là chỗ hai cách khác nhau một cách kiểm chứng được.

**Điều kiện để đổi hướng.**

- G1a FAIL không sửa được → quay lại ECL-v1 với F = 0.
- G1b FAIL → giữ EGC như phương pháp kỹ thuật, bỏ tuyên bố Go-CLS.
- G2 FAIL → thu hẹp thành "EGC giải thích được và không làm hại", không tuyên bố cải thiện độ chính xác.

# 14. Proposed Machine Learning Algorithm

## 14.1 Problem formulation (đặc tả 10.1)

- **Dữ liệu.** $\mathcal D=\{(x_i,y_i)\}_{i=1}^n$ i.i.d. từ $P$ chưa biết trên $\mathcal X\times\mathcal Y$, với $\mathcal X\subseteq(\mathbb R\cup\{\text{NaN}\})^d$.
- **Bài toán.** Hồi quy dạng bảng (đã cài đặt). Phân loại nhị phân được đặc tả ở 15.8 (chưa cài). Đa lớp, ảnh, văn bản, chuỗi thời gian nằm ngoài phạm vi v2.0.
- **Đầu ra.** Gồm ba thành phần:
  - (i) predictor hệ kép $u(x)=G(x)+F\big(x;\,X_{\rm ctx},\,y_{\rm ctx}-G(X_{\rm ctx})\big)$;
  - (ii) lõi tri thức tường minh $G$, là danh sách khối có ý nghĩa;
  - (iii) chứng nhận: các đoạn hợp nhất được chứng nhận, e-value và số mẫu V đã dùng.
- **Giả định.**
  - (A1) i.i.d.; dữ liệu test từ cùng $P$ cho các bảo đảm. Cổng mới lạ là thiết kế cho ngoại suy, không có bảo đảm dưới dịch chuyển.
  - (A2) Loss chứng nhận Lipschitz theo $u$.
  - (A3) Phép chia S/V ngẫu nhiên, độc lập với dữ liệu, thực hiện trước mọi bước.
  - (A4) Mọi thành phần của F (siêu tham số kernel, ngưỡng quen thuộc, hoặc TFM tiền huấn luyện) chỉ phụ thuộc S và nguồn ngẫu nhiên nội bộ, không phụ thuộc V.
- **Mục tiêu.** Population risk $R(u)=\mathbb E_P\,\ell(Y,u(X))$ thấp, *với ràng buộc*: xác suất có ít nhất một bước hợp nhất được chứng nhận mà không cải thiện hệ kép ít nhất γ là ≤ α.
- **Hệ quả của ràng buộc.** Với xác suất ≥ 1−α, hệ đầu ra không tệ hơn hệ chỉ-bộ-nhớ cùng loại.
- **Giới hạn cần vượt qua:** P1–P3 (Mục 5).

## 14.2 Core learning principle (đặc tả 10.2)

> **Nguyên lý hợp nhất có cổng bằng chứng.** Tri thức tồn tại ở hai dạng: *ký ức* (ngữ cảnh + bộ nhớ in-context/phi tham số) và *quy luật* (khối cấu trúc tường minh). Một quy luật $h$ chỉ được chuyển từ dạng ký ức sang dạng quy luật nếu một e-process hợp lệ, tính trên dữ liệu chưa dùng, bác bỏ $H_0$: *"hệ kép sau khi hợp nhất $h$, với bộ nhớ thích nghi lại trên phần dư mới, không tốt hơn hệ hiện tại ít nhất γ"*. Ngoài vùng quen thuộc của ngữ cảnh, bộ nhớ rút lui; chỉ quy luật đã được chứng nhận được dùng để ngoại suy.

Các thành phần của nguyên lý, theo đặc tả 10.2:

- **Cơ chế học.** Hệ nhanh "học" tức thời bằng cách đặt dữ liệu vào ngữ cảnh. Hệ chậm học theo bước rời rạc, và mỗi bước phải được chứng nhận.
- **Trích xuất thông tin.** Đại lượng then chốt là $\Delta(x)$, thay đổi của dự đoán hệ kép khi một khối được hợp nhất. Với bộ nhớ tuyến tính, $\Delta=h-W h(X_{\rm ctx})$. Vì vậy chỉ phần của $h$ mà bộ nhớ chưa nắm được mới có giá trị.
- **Biểu diễn và cập nhật tri thức.** G là tổng các khối có clip. F không có tham số học trên dữ liệu đích; trạng thái của F là ngữ cảnh $(X_{\rm ctx},\,y_{\rm ctx}-G)$.
- **Suy luận.** $u(x)=G(x)+s(x)\,[\text{đóng góp của bộ nhớ}]$, trong đó $s(x)\in[0,1]$ là độ quen thuộc.
- **Khác biệt bản chất.** Thuật toán hiện tại chọn một vị trí trên phổ ghi nhớ ↔ quy luật trước khi thấy dữ liệu. EGC để *bằng chứng* quyết định vị trí đó cho từng quy luật.

## 14.3 Luồng xử lý

```
 D ──(chia ngẫu nhiên cố định)──► S (60%)                                      V (40%)
                                   │                                             │
 HỆ NHANH F (chỉ S)                │                                             │
   F_S : bộ nhớ trên ngữ cảnh S (kernel ridge | TabPFN | TabICL), ngưỡng quen    │
         thuộc q05 từ S; W_VS = F_S tại V, W_SS = F_S tại S                      │
   F^(k): bộ nhớ trên fold-train của S (cho cross-fitting trung thực)            │
                                   │                                             │
 PROPOSAL ENGINE (chỉ S)           ▼                                             │
   G ← median(y_S); lặp t = 1..T_max:                                            │
     với mỗi khối c: fit trên phần dư Huber của G (fold-train)                   │
        Δ_c = h_c(te) − W^(k) h_c(tr)     (thay đổi hệ kép, OOF)                 │
        η*  = argmin_η Σ ℓ(y, u_joint + η Δ_c) ;  D_joint, D_G                   │
        điểm = SNR( (1−β) D_joint + β D_G ),  yêu cầu mean(D_joint) > γ          │
     chọn khối tốt nhất → G ← G + η* h ; ghi Δ trên S và V                       │
   đường cong OOF hệ kép C_t ; T = argmin C_t                                    │
                                   │                                             │
 CERTIFICATION ENGINE (ECL, chỉ V) ▼                                             │
   tham chiếu: u_V^0 = f0 + W_VS (y_S − f0)     (hệ chỉ-bộ-nhớ)          ◄───────┘
   checkpoint c: u_V^c = u_V^0 + clip(Σ_{s≤c} Δ_s(V), ±M)
   baseline mode: Bonferroni trên checkpoint hình học; chọn c chứng nhận có V-loss nhỏ nhất
                                   │
 ĐẦU RA: G_cert, F_S, chứng nhận   ▼   refit: phát lại cấu trúc trên S∪V, ngữ cảnh mới (không chứng nhận)
```

# 15. Complete Mathematical Formulation

## 15.1 Ký hiệu (bổ sung cho bảng ký hiệu V1)

| Ký hiệu | Ý nghĩa | Mặc định |
|:--|:--|:--|
| $F(x;\,X_{\rm ctx},r)$ | Bộ nhớ: dự đoán phần dư $r$ tại $x$ từ ngữ cảnh | kernel ridge RBF |
| $k(x,x')$ | Kernel RBF trên đặc trưng chuẩn hóa bằng thống kê của S | $\exp(-\gamma_k\|z-z'\|^2)$ |
| $\gamma_k$ | Bề rộng kernel | $1/\mathrm{median}\|z_i-z_j\|^2$ (mẫu con 500 điểm của S) |
| $\lambda$ | Ridge của bộ nhớ | LOO dạng đóng trên $\{10^{-3},10^{-2},10^{-1},1,10\}$ |
| $W(x)$ | Hàng trọng số: $k(x,X_{\rm ctx})(K+\lambda I)^{-1}$ | — |
| $s(x)$ | Độ quen thuộc: $\min\big(1,\ \bar k(x)/q_{05}\big)$, với $\bar k(x)=\frac1{n_{\rm ctx}}\sum_jk(x,x_j)$ | $q_{05}$ = quantile 5% của $\bar k$ trên ngữ cảnh |
| $G$ | Hệ chậm: $f_0+\sum_t\eta_t\,\mathrm{clip}(h_t,\pm H_t)$ | $f_0=\mathrm{median}(y_S)$ |
| $u$ | Dự đoán hệ kép | $G+s\cdot W(y_{\rm ctx}-G(X_{\rm ctx}))$ |
| $\Delta_t(x)$ | Thay đổi hệ kép do bước $t$ | xem 15.3 |
| $\beta$ | Trọng số gain "G đứng riêng" khi xếp hạng | 0.5 |
| $T_{\max}$ | Số bước tối đa của đường S | 32 |

Các ký hiệu $S,V,\alpha,\gamma,\ell,L_\ell,K,\eta,H,M,B,\Lambda$ giữ nguyên như V1. Loss mặc định là Huber với $\delta=1.345\cdot1.4826\cdot\mathrm{MAD}(y_S)$.

## 15.2 Hệ nhanh: bộ nhớ kernel có cổng mới lạ

Ngữ cảnh $(X_{\rm ctx},r)$ với $X_{\rm ctx}=X_S$ (hoặc fold-train của S khi cross-fitting). Ký hiệu $Z$ là đặc trưng chuẩn hóa bằng trung bình và độ lệch chuẩn của ngữ cảnh, với NaN → 0. Đặt $K_{ij}=k(z_i,z_j)$, phân rã $K=Q\Lambda_KQ^\top$ và
$$\lambda=\arg\min_{\lambda\in\{10^{-3},\dots,10\}}\frac1{n}\sum_i\Big(\frac{r_i-[H_\lambda r]_i}{1-[H_\lambda]_{ii}}\Big)^2,\quad H_\lambda=K(K+\lambda I)^{-1}\quad(\text{LOO dạng đóng}).$$

**Dự đoán bộ nhớ:**
$$F(x;X_{\rm ctx},r)=s(x)\,k(x,X_{\rm ctx})(K+\lambda I)^{-1}r=:W(x)\,r .$$

**Cổng mới lạ.** $s(x)=\min\big(1,\bar k(x)/q_{05}\big)$. Với mọi điểm có mật độ ngữ cảnh ít nhất bằng quantile 5% của chính ngữ cảnh, $s=1$ và bộ nhớ không đổi. Ngoài vùng, $s\to0$ nên $u\to G$. Ngưỡng chỉ dùng S (A4).

**Bộ nhớ TFM (kế hoạch đầy đủ).** $F(x;X_{\rm ctx},r)=\mathrm{TFM}(x\mid\{(x_j,r_j)\})$, tức là gọi TFM hồi quy với nhãn là phần dư. Không cần tuyến tính. Cổng mới lạ dùng phương sai dự đoán của TFM hoặc $\bar k$ trên embedding.

## 15.3 Thay đổi hệ kép khi hợp nhất

Cho hệ hiện tại $(G,F)$ và ứng viên $h$ (đã clip) với bước $\eta$. Hệ mới là $(G+\eta h,\ F)$, với bộ nhớ đặt trên phần dư mới:
$$u_{\rm new}(x)-u(x)=\eta h(x)+F\big(x;X_{\rm ctx},y-G-\eta h\big)-F\big(x;X_{\rm ctx},y-G\big).$$
Với bộ nhớ tuyến tính theo nhãn (kernel ridge, kNN, mọi smoother tuyến tính):
$$\boxed{\ \Delta(x)=\eta\big(h(x)-W(x)\,h(X_{\rm ctx})\big)\ }$$
Với TFM, dùng công thức tổng quát (hai lần gọi in-context).

*Diễn giải.* Nếu bộ nhớ tái tạo được $h$ trên ngữ cảnh ($W h(X_{\rm ctx})\approx h(x)$) thì $\Delta\approx0$: hợp nhất không thay đổi dự đoán và không tạo bằng chứng. Đó là cơ chế khử trùng lặp (Mệnh đề 10).

## 15.4 Proposal engine trên hệ kép (chỉ S)

Chia S thành $K$ fold $\{(I^{tr}_k,I^{te}_k)\}$. Mỗi fold có:

- bộ nhớ riêng $W^{(k)}=W(\cdot\,;X_{I^{tr}_k})$, tính tại $X_{I^{te}_k}$;
- hai trạng thái hệ chậm $G^{(k)}_{tr}$ và $G^{(k)}_{te}$, đều chỉ fit trên $I^{tr}_k$.

Dự đoán OOF của hệ kép là
$$\tilde u_i=G^{(k)}_{te,i}+\big[W^{(k)}(y_{tr}-G^{(k)}_{tr})\big]_i,\qquad i\in I^{te}_k .$$
Tại bước $t$, với mỗi ứng viên $c$ trong thư viện (CONST, LIN, SHAPE(j), PAIR(j,k), như V1 §15.3):
$$h^{(k)}_c=\mathrm{Fit}_c\big(X_{I^{tr}_k},\ \mathrm{clip}(y-G^{(k)}_{tr},\pm\delta)\big),\quad H^{(k)}_c=q_{0.995}|h^{(k)}_c(X_{I^{tr}_k})|,$$
$$\delta^{(k)}_{c,i}=\mathrm{clip}(h^{(k)}_c(x_i))-\big[W^{(k)}\mathrm{clip}(h^{(k)}_c(X_{I^{tr}_k}))\big]_i,\qquad i\in I^{te}_k,$$
$$\eta^*_c=\arg\min_{\eta\in[0,1]}\sum_{i\in S}\ell(y_i,\tilde u_i+\eta\delta_{c,i}),$$
$$D^{\rm joint}_{c,i}=\ell(y_i,\tilde u_i)-\ell(y_i,\tilde u_i+\eta^*_c\delta_{c,i}),\qquad D^{G}_{c,i}=\ell(y_i,G_{te,i})-\ell(y_i,G_{te,i}+\eta^*_c\,\mathrm{clip}(h^{(k)}_c(x_i))).$$
Ứng viên hợp lệ nếu $\overline{D^{\rm joint}_c}>\gamma$. Điểm xếp hạng là
$$\mathrm{SNR}_c=\frac{\mathrm{mean}(D^{\beta}_c)}{\mathrm{sd}(D^{\beta}_c)},\qquad D^{\beta}_c=(1-\beta)D^{\rm joint}_c+\beta D^{G}_c .$$
Chọn $c_t=\arg\max\mathrm{SNR}_c$. Cập nhật $G^{(k)}_{tr},G^{(k)}_{te}$ bằng $\eta^*h^{(k)}$. Fit khối trên toàn S lên phần dư của $G_S$ để được $h_t$ và $H_t$. Ghi lại:
$$\mathrm{inc}^S_t=\eta^*\big(h_t(X_S)-W_{SS}h_t(X_S)\big),\qquad \mathrm{inc}^V_t=\eta^*\big(h_t(X_V)-W_{VS}h_t(X_S)\big).$$
Đường cong $C_t=\frac1{n_S}\sum_i\ell(y_i,\tilde u^{(t)}_i)$. Đường dừng ở $T=\arg\min_tC_t$.

*Lý do có β.* Gain hệ kép đơn thuần ưu tiên khối "bù cho chỗ yếu của bộ nhớ trên ngữ cảnh". Các khối đó có thể không phải quy luật ngoại suy được (Phát hiện 2). Thành phần $D^G$ ưu tiên khối có giá trị *tự thân*. Yêu cầu $\overline{D^{\rm joint}}>\gamma$ bảo đảm khối vẫn có ích cho hệ kép. β chỉ ảnh hưởng *đề xuất*, không ảnh hưởng tính hợp lệ.

## 15.5 Certification engine (tái dùng ECL)

- **Hệ tham chiếu (chỉ bộ nhớ):** $u^0_V=f_0+W_{VS}(y_S-f_0)$.
- **Checkpoint $c$:** $u^c_V=u^0_V+\mathrm{clip}\big(\sum_{t\le c}\mathrm{inc}^V_t,\pm M_c\big)$, với $M_c=q_{0.995}\big|\sum_{t\le c}\mathrm{inc}^S_t\big|$.
- **Thống kê:** $Z_i=\big(\ell(y_i,u^0_i)-\ell(y_i,u^c_i)-\gamma\big)/(\delta M_c+\gamma)\in[-1,1]$.
- **E-process và chứng nhận:** như V1 §15.5 (lưới $\Lambda$, ngưỡng $\log(1/a^\star)$).
- **Baseline mode (mặc định):** checkpoint hình học $\{1,2,4,\dots\}\cup\{T\}$, mức $\alpha/|\mathcal C|$. Chọn checkpoint được chứng nhận có V-loss nhỏ nhất. Không có chứng nhận thì đầu ra là hệ chỉ-bộ-nhớ.
- **Monotone mode:** fixed-sequence, như V1, dùng trên $(u^{a},u^{c})$.

## 15.6 Dự đoán và refit

**Dự đoán (mô hình đã chứng nhận, fit trên S).** Với các đoạn đã chứng nhận $(a,b,M)$:
$$u(x)=f_0+W_S(x)(y_S-f_0)+\sum_{(a,b,M)}\mathrm{clip}\Big(\sum_{t=a+1}^{b}\eta_t\big(h_t(x)-W_S(x)h_t(X_S)\big),\pm M\Big).$$

- **Lesion** (`memory=False`): $G(x)=f_0+\sum_t\eta_t\,\mathrm{clip}(h_t(x),\pm H_t)$.
- **Đường không cổng** (`path=True`): như trên nhưng dùng toàn bộ đường $1..T$, không clip đoạn.

**Refit (không chứng nhận; H23).** Phát lại cấu trúc đã chứng nhận (loại khối, thứ tự, $\eta$) trên $S\cup V$: $G_{\rm rf}$. Bộ nhớ mới được dựng trên ngữ cảnh $(X_{S\cup V},\ y-G_{\rm rf})$, gồm cả $\lambda$, $\gamma_k$, $q_{05}$ mới. Dự đoán là $G_{\rm rf}(x)+W_{\rm rf}(x)(y-G_{\rm rf})$.

## 15.7 Siêu tham số và lý do

- $\alpha=0.05$, $\gamma=0$, `val_frac`=0.4, $K=3$: như V1.
- $T_{\max}=32$. Smoke cho thấy tăng lên 64 không đổi kết quả (H24). Lý do là checkpoint được chứng nhận, không phải trần.
- $\beta=0.5$: được kiểm định thưa ở {0, 0.5, 1} trong J1.6.
- Thư viện chỉ họ additive {CONST, LIN, SHAPE, PAIR}. Bộ nhớ đã bắt cấu trúc cục bộ, nên TREE, GBLOCK, RFF của V1 bị loại để G giữ tính giải thích và ngoại suy.
- Bộ nhớ: $\gamma_k$ theo median heuristic; $\lambda$ theo LOO dạng đóng. Không tune theo V.
- Ngưỡng quen thuộc: quantile 5%. Độ nhạy {2%, 10%} chưa có giả thuyết hay job riêng (backlog, giữ thưa).

## 15.8 Đặc tả phân loại nhị phân (J2.6, chưa cài)

- **Loss:** log-loss bị cắt ($\bar p\in[10^{-3},1-10^{-3}]$, $L_\ell=1$).
- **Hệ kép trên logit:** $u=G+F(x;X_{\rm ctx},r)$ với $r$ là phần dư gradient $y-\bar p(G)$, nhân với hệ số $1/\max(\bar p(1-\bar p),0.05)$ (bước Newton cục bộ, chặn). Bộ nhớ là kernel ridge trên $r$ đã chặn ở $\pm4$.
- **Với TFM phân loại:** dùng logit của TFM với ngữ cảnh gốc, và *offset* $G$ được đưa vào như đặc trưng phụ. Đây là phương án dự phòng nếu không truyền được offset. Phải đánh dấu "không còn công thức Δ đóng" và dùng công thức tổng quát của 15.3.
- **Chứng nhận:** như hồi quy, với $B=M+\gamma$.

## 15.9 Các lựa chọn thiết kế bị loại (và lý do)

- *Gain trên phần dư cố định* (boosting lên bộ nhớ): bỏ qua việc bộ nhớ thích nghi lại, nên chứng nhận cả cấu trúc dư thừa. Được giữ làm ablation (J2.2).
- *Hệ chậm có TREE/GBLOCK:* làm mờ ranh giới với bộ nhớ, G mất khả năng ngoại suy (cây là hằng ngoài miền).
- *Bộ nhớ học được (attention huấn luyện trên S):* phải tách thêm dữ liệu để tránh rò rỉ, nên để backlog (I39).
- *Cổng mới lạ mềm theo phương sai posterior Gaussian:* cần thêm giả định nhiễu, nên để backlog (D21). Phiên bản mật độ đơn giản hơn và không có tham số.
- *Chứng nhận so với hằng số như V1:* bảo đảm yếu (Ins-4).

# 16. Theoretical Analysis

**Bối cảnh chung.**

- $U$ là mọi nguồn ngẫu nhiên nội bộ (phép chia, seed, mẫu con để chọn $\gamma_k$).
- Mọi đối tượng sau đều đo được theo $\sigma(S,U)$: tham số bộ nhớ ($\gamma_k,\lambda,q_{05}$), các hàm $W_S(\cdot)$, khối $h_t$, $\eta_t$, $H_t$, $M_c$, tập checkpoint, và với bộ nhớ TFM, cả trọng số tiền huấn luyện (độc lập dữ liệu).
- Theo (A3), $V$ i.i.d. $P$ và độc lập với $(S,U)$.
- Nhãn: **[ĐỊNH LÝ]** chứng minh đầy đủ; **[PHÁC THẢO]**; **[CONJECTURE]**.

## 16.1 Engine chứng nhận (kế thừa V1, chứng minh đầy đủ)

**Lemma 1 (e-process trộn) [ĐỊNH LÝ].** Cho dãy $(Z_i)$ thích nghi với lọc $(\mathcal G_i)$, $Z_i\ge-1$ và $\mathbb E[Z_i\mid\mathcal G_{i-1}]\le0$. Với $\lambda\in[0,1)$, đặt $W_m(\lambda)=\prod_{i\le m}(1+\lambda Z_i)$. Với trọng số $\pi_\lambda\ge0$, $\sum\pi_\lambda=1$ trên lưới hữu hạn $\Lambda$, đặt $\mathcal M_m=\sum_\lambda\pi_\lambda W_m(\lambda)$. Khi đó $\Pr(\exists m:\mathcal M_m\ge1/a)\le a$ với mọi $a\in(0,1]$.

*Chứng minh.* $1+\lambda Z_i\ge1-\lambda>0$ nên $W_m\ge0$. Ta có $\mathbb E[W_m\mid\mathcal G_{m-1}]=W_{m-1}(1+\lambda\,\mathbb E[Z_m\mid\mathcal G_{m-1}])\le W_{m-1}$, nên $W(\lambda)$ là supermartingale không âm với $W_0=1$. Tổ hợp lồi của các supermartingale không âm là supermartingale không âm, với $\mathcal M_0=1$. Bất đẳng thức cực đại của Ville [R25] cho $\Pr(\sup_m\mathcal M_m\ge c)\le\mathcal M_0/c$. $\square$

**Định lý 1 (một chứng nhận) [ĐỊNH LÝ].** Cho $g_a,g_c$ đo được theo $\sigma(S,U)$ sao cho $|\ell(y,g_c(x))-\ell(y,g_a(x))|\le L_\ell M$ với mọi $(x,y)$; điều này được bảo đảm bởi clip $\pm M$ và tính Lipschitz. Nếu $H_0:R(g_a)-R(g_c)\le\gamma$ đúng, thì $\Pr(\text{chứng nhận ở mức }a^\star\mid S,U)\le a^\star$.

*Chứng minh.* $D_i\ge-L_\ell M$ kéo theo $Z_i=(D_i-\gamma)/(L_\ell M+\gamma)\ge-1$. Có điều kiện theo $(S,U)$, các $Z_i$ i.i.d. với kỳ vọng $(R(g_a)-R(g_c)-\gamma)/B\le0$. Áp dụng Lemma 1 với $\mathcal G_i=\sigma(S,U,v_1,\dots,v_i)$. $\square$

**Định lý 2 (path, monotone, fixed-sequence) [ĐỊNH LÝ].** Lịch checkpoint chỉ phụ thuộc $S$ và checkpoint đã chứng nhận trước đó. Do vậy, trên nhánh "mọi kiểm định trước đều chứng nhận", nó sinh ra một dãy đoạn $(a_k,c_k)$ và mô hình $g_k$ đo được theo $\sigma(S,U)$. Thủ tục kiểm định $k=1,2,\dots$ theo thứ tự, mỗi kiểm định ở mức $\alpha$ *đầy đủ* trên *toàn bộ* V, và dừng tại lần thất bại đầu tiên. Khi đó
$$\Pr\big(\exists k\text{ được chứng nhận mà }H_{0,k}:R(g_{k-1})-R(g_k)\le\gamma\text{ đúng}\ \big|\ S,U\big)\le\alpha,$$
và trên biến cố bù: $R(g_k)<R(g_{k-1})-\gamma$ với mọi đoạn được chứng nhận.

*Chứng minh.* Đặt $k^*=\min\{k:H_{0,k}\text{ đúng}\}$, đo được theo $\sigma(S,U)$. Nếu không tồn tại thì khẳng định hiển nhiên. Vì thủ tục dừng ở lần thất bại đầu tiên, một chứng nhận sai tại $k\ge k^*$ đòi hỏi kiểm định $k^*$ đã được thực hiện và được chứng nhận. Do đó biến cố cần chặn nằm trong {kiểm định $k^*$ chứng nhận}. Theo Định lý 1, xác suất của biến cố này $\le\alpha$. Lập luận không cần độc lập giữa các kiểm định dùng chung V. $\square$

**Định lý 3 (path, baseline mode) [ĐỊNH LÝ].** Với tập checkpoint $\mathcal C$ đo được theo $\sigma(S,U)$, nếu mỗi $g_c$ được kiểm định so với $f_0$ ở mức $\alpha/|\mathcal C|$, thì $\Pr(\exists c\in\mathcal C\text{ chứng nhận sai}\mid S,U)\le\alpha$. Vì vậy, *với mọi quy tắc chọn* $\hat c$ trong các checkpoint được chứng nhận (kể cả quy tắc dựa vào V-loss), với xác suất $\ge1-\alpha$: $R(g_{\hat c})<R(f_0)-\gamma$.

*Chứng minh.* Union bound trên $|\mathcal C|$ biến cố, mỗi biến cố có xác suất $\le\alpha/|\mathcal C|$ theo Định lý 1. Trên biến cố bù, *mọi* checkpoint được chứng nhận đều thỏa đối thuyết, nên quy tắc chọn không ảnh hưởng. $\square$

**Định lý 4 (fresh) [ĐỊNH LÝ].** Kiểm định thứ $\tau\le T_{\rm tests}$ ở mức $\alpha/T_{\rm tests}$ dùng các điểm $v_{p_\tau+1},v_{p_\tau+2},\dots$, trong đó $p_\tau$ là con trỏ sau khi kiểm định trước kết thúc. Ứng viên và ngân sách có thể phụ thuộc $S,U$ và mọi điểm V đã dùng. Khi đó FWER $\le\alpha$.

*Chứng minh.* Đặt $\mathcal G_\tau=\sigma(S,U,v_1,\dots,v_{p_\tau})$; $p_\tau$ là thời điểm dừng đối với lọc tự nhiên của dãy V được bổ sung $(S,U)$. Vì dãy V i.i.d., các điểm sau $p_\tau$ là i.i.d. $P$ và độc lập với $\mathcal G_\tau$ (tính Markov mạnh của dãy i.i.d.). Ứng viên thứ $\tau$ đo được theo $\mathcal G_\tau$, nên áp dụng Định lý 1 có điều kiện, rồi union bound trên $\le T_{\rm tests}$ kiểm định. $\square$

**Định lý 5 (reuse) [ĐỊNH LÝ].** Tại vòng $a$ và thứ hạng $j\le L$, ứng viên là hàm của $(S,U)$ và lịch sử thứ hạng được chấp nhận $h\in[L]^{a-1}$. Kiểm định ở mức $\alpha/(A_{\max}L^a)$ trên toàn bộ V cho FWER $\le\alpha$.

*Chứng minh.* Liệt kê mọi cặp $(h,j)$. Ứng viên của mỗi cặp là cố định khi biết $(S,U)$, nên Định lý 1 áp dụng cho từng cặp. Tổng các mức: $\sum_{a\le A_{\max}}L^{a-1}\cdot L\cdot\alpha/(A_{\max}L^a)=\alpha$. $\square$

**Hệ quả 1 (cải thiện an toàn) [ĐỊNH LÝ].** Nếu $f_0$ là bất kỳ predictor nào đo được theo $\sigma(S,U)$ (ví dụ GBDT fit trên S), thì với xác suất $\ge1-\alpha$ đầu ra $f_{\rm out}$ của ECL thỏa $R(f_{\rm out})\le R(f_0)$. Cụ thể: $R(f_{\rm out})<R(f_0)-A\gamma$ (monotone, $A$ đoạn) hoặc $R(f_{\rm out})<R(f_0)-\gamma$ khi có chứng nhận (baseline). *Phạm vi:* bảo đảm áp dụng cho mô hình fit trên S, **không** cho bản refit trên $S\cup V$.


## 16.2 Tính hợp lệ của cổng hợp nhất

**Định lý 6 (cổng trên hệ kép) [ĐỊNH LÝ].** Xét EGC ở baseline mode. Hệ tham chiếu là $u^0(x)=f_0+W_S(x)(y_S-f_0)$, checkpoint $c\in\mathcal C$ là
$$u^c(x)=u^0(x)+\mathrm{clip}\Big(\sum_{t\le c}\eta_t\big(h_t(x)-W_S(x)h_t(X_S)\big),\pm M_c\Big),$$
và loss Huber $\ell_\delta$ với $\delta$ tính từ S. Khi đó
$$\Pr\Big(\exists c\in\mathcal C\ \text{được chứng nhận mà}\ R(u^0)-R(u^c)\le\gamma\ \Big|\ S,U\Big)\le\alpha .$$
Do đó, với mọi quy tắc chọn trong các checkpoint được chứng nhận, với xác suất $\ge1-\alpha$: $R(u_{\rm out})<R(u^0)-\gamma$ khi có chứng nhận, và $u_{\rm out}=u^0$ khi không có.

*Chứng minh.* Ta kiểm tra điều kiện của Định lý 3 với $g_a=u^0$ và $g_c=u^c$.

1. *Đo được:* $W_S(x)=s(x)k(x,X_S)(K+\lambda I)^{-1}$, trong đó $k$ dùng $\gamma_k$ và chuẩn hóa từ S, $\lambda$ chọn bằng LOO trên S, $s$ dùng $q_{05}$ từ S. Vậy với mỗi $x$ cố định, $W_S(x)$ là hàm đo được của $(S,U)$. Tương tự cho $h_t$, $\eta_t$ (line search trên OOF của S), $M_c$ (quantile trên S) và $\mathcal C$. Vậy $u^0$, $u^c$ là predictor cố định khi biết $(S,U)$.
2. *Bị chặn:* $|u^c(x)-u^0(x)|\le M_c$ do clip; $\ell_\delta$ là $\delta$-Lipschitz theo $u$. Vậy $|\ell(y,u^0(x))-\ell(y,u^c(x))|\le\delta M_c$ với mọi $(x,y)$, và $Z_i\in[-1,1]$.

Áp dụng Định lý 1 cho từng $c$ ở mức $\alpha/|\mathcal C|$, rồi union bound (Định lý 3). $\square$

*Nhận xét.* Tính hợp lệ không phụ thuộc vào cách đề xuất khối (gradient, β, LLM, con người), miễn đề xuất chỉ dùng S. Đó là Ins-5.

**Hệ quả 2 (không tệ hơn bộ nhớ) [ĐỊNH LÝ].** Với xác suất $\ge1-\alpha$: $R(u_{\rm out})\le R(u^0)$. Khi bộ nhớ là TFM, $u^0$ chính là TFM dùng ngữ cảnh S. Phạm vi: mô hình fit trên S. Bản refit không có bảo đảm (H23).

*Giới hạn trung thực.* Bảo đảm chỉ có giá trị bằng mốc $u^0$. Với bộ nhớ kernel ở n nhỏ, $u^0$ yếu, nên "không tệ hơn $u^0$" không loại trừ việc tệ hơn HGB. Smoke n=500 cho thấy đúng điều đó (Phát hiện 4).

**Mệnh đề 10 (cấu trúc dư thừa không được chứng nhận) [ĐỊNH LÝ].**

- (a) *Dư thừa chính xác.* Nếu với mọi $t\le c$, $h_t(x)=W_S(x)h_t(X_S)$ với $P_X$-hầu hết $x$, thì $u^c=u^0$ $P_X$-h.k.n. Khi đó $H_0$ đúng với mọi $\gamma\ge0$, và với $\gamma>0$ checkpoint $c$ không bao giờ được chứng nhận ($Z_i=-1$ với mọi $i$). Quy ước cài đặt: checkpoint có $M_c=0$ bị bỏ qua.
- (b) *Dư thừa xấp xỉ.* Nếu $\sup_x|h_t(x)-W_S(x)h_t(X_S)|\le\varepsilon_t$, thì $|R(u^c)-R(u^0)|\le\delta\sum_{t\le c}\eta_t\varepsilon_t$. Vì vậy, với $\gamma\ge\delta\sum\eta_t\varepsilon_t$, xác suất chứng nhận $c$ là $\le\alpha/|\mathcal C|$.

*Chứng minh.* (a) Thay vào định nghĩa của $u^c$: tổng trong clip bằng 0. Với $\gamma>0$, $Z_i=-\gamma/\gamma=-1$, nên $W_m(\lambda)=(1-\lambda)^m\le1$ và không bao giờ vượt $1/a^\star>1$. (b) Lipschitz của $\ell_\delta$ và $|\mathrm{clip}(a)|\le|a|$ cho $|u^c-u^0|\le\sum\eta_t\varepsilon_t$. Khi đó $H_0$ đúng, và áp dụng Định lý 6. $\square$

*Ý nghĩa và tương phản.* Một quy trình "boosting lên bộ nhớ" kiểm định gain của $h$ trên phần dư *cố định* $y-u^0$. Quy trình đó có thể chứng nhận $h$ ngay cả khi bộ nhớ, sau khi đặt lại trên phần dư mới, sẽ tự tái tạo $h$. Khi ấy hai thành phần đếm cùng một tín hiệu hai lần. Mệnh đề 10 không đúng cho quy trình đó. J1.2 (SYN-REDUND) và biến thể J2.2 đo khác biệt này.

*Lưu ý kỹ thuật.* Với kernel ridge, $W_S(x)\mathbf 1\ne1$ nói chung (hàng không chuẩn hóa), nên khối CONST *không* dư thừa chính xác. Điều này đúng với thực tế: bộ nhớ ridge co về 0, và dịch hằng có giá trị thật.

**Mệnh đề 11 (cổng mới lạ) [ĐỊNH LÝ].**

- (a) Vì $s(\cdot)$ chỉ phụ thuộc $(S,U)$, Định lý 6 và Hệ quả 2 giữ nguyên khi có cổng mới lạ.
- (b) Với kernel RBF, nếu $\|z(x)\|\to\infty$ thì $\bar k(x)\to0$, nên $s(x)\to0$, $W_S(x)\to0$, và
$$u(x)\ \to\ f_0+\sum_{(a,b,M)}\mathrm{clip}\Big(\sum_{t=a+1}^b\eta_th_t(x),\pm M\Big).$$
Đây là phần tri thức đã chứng nhận (với clip theo đoạn).

*Chứng minh.* (a) như Định lý 6, bước 1. (b) $0\le k\le1$ và $k(x,x_j)\to0$ với mọi $j$ cố định; số $j$ hữu hạn. $\square$

*Giới hạn.* Mệnh đề 11(b) nói *cái gì* được dùng ngoài miền, không nói nó *đúng*. Khối SHAPE dạng cây là hằng ngoài miền; chỉ LIN (và PROJ, ký hiệu) thật sự ngoại suy. Đây là lý do ngoại suy của EGC trong smoke vẫn kém ECL-v1. ECL-v1 dùng nhiều LIN hơn vì không có bộ nhớ cạnh tranh tín hiệu (Phát hiện 1, H24).

## 16.3 Độ phức tạp bị chặn bởi bằng chứng; power

Các kết quả dưới đây của V1 giữ nguyên cho EGC, với $Z$ là thống kê của hệ kép.


**Mệnh đề 4 [ĐỊNH LÝ].** Vì $|D|\le L_\ell M$, ta có $Z\in[-1,1]$, nên $\mathcal M_m\le(1+\lambda_{\max})^m$.

- (a) *Fresh:* mỗi chứng nhận cần ít nhất $\log(T_{\rm tests}/\alpha)/\log(1+\lambda_{\max})$ điểm tươi. Do đó số bước được chấp nhận $A\le n_V\log(1+\lambda_{\max})/\log(T_{\rm tests}/\alpha)$. Với mặc định: $A\le0.10\,n_V$.
- (b) *Reuse:* chứng nhận ở vòng $a$ đòi hỏi $n_V\log(1+\lambda_{\max})\ge\log(A_{\max}L^a/\alpha)$. Suy ra $A\le\big(n_V\log(1+\lambda_{\max})-\log(A_{\max}/\alpha)\big)/\log L$.
- (c) *Monotone với $\gamma>0$:* trên biến cố tốt của Định lý 2, $A\le(R(f_0)-\inf_fR(f))/\gamma$.

*Diễn giải.* Độ phức tạp (số quyết định cấu trúc được chấp nhận) bị chặn bởi *bằng chứng*, đo bằng nats của $V$ hoặc bằng mức cải thiện tối thiểu, chứ không bởi một hyperparameter capacity. Các cận này lỏng. Độ chặt chưa có job đo riêng trong V2.



**Mệnh đề 5 (số mẫu cần để chứng nhận) [PHÁC THẢO].** Xét một ứng viên cố định với $Z$ i.i.d. trong $[-1,1]$, $\mu=\mathbb EZ>0$, $s^2=\mathbb EZ^2$. Đặt $\lambda^*=\mu/(2s^2)$, $g^*=\mu^2/(4s^2)$ và giả sử $\lambda^*\in[0.005,0.5]$. Khi đó lưới $\Lambda$ (tỉ số liên tiếp $r=(0.9/0.005)^{1/19}\approx1.314$) chứa $\lambda_k\in[\lambda^*/r,\lambda^*]$. Dùng $\log(1+x)\ge x-x^2$ với $|x|\le\frac12$:
$$\mathbb E\log(1+\lambda_kZ)\ \ge\ \lambda_k\mu-\lambda_k^2s^2\ \ge\ (2/r-1/r^2)\,g^*\ \ge\ 0.94\,g^*.$$
Vì $\log\mathcal M_m\ge\log W_m(\lambda_k)-\log20$, luật số lớn cho thấy việc chứng nhận xảy ra hầu chắc chắn. Thời điểm vượt ngưỡng xấp xỉ
$$m\approx\frac{\log(1/a^\star)+\log20}{0.94\,g^*}\approx4.26\,\frac{s^2}{\mu^2}\big(\log\tfrac1{a^\star}+3.0\big).$$
Phiên bản xác suất cao hữu hạn mẫu suy ra từ bất đẳng thức tập trung cho martingale có số gia bị chặn ($\log(1+\lambda_kZ)\in[\log\frac12,\log\frac32]$). Việc viết chặt bước này là nhiệm vụ lý thuyết T-1 (Mục 31).

*Hệ quả định lượng.*

- (i) Với $a^\star=0.05$: $m\approx25.6\,s^2/\mu^2$. Một z-test một phía cỡ mẫu cố định, power 80%, cần $\approx6.2\,\sigma^2/\mu^2$. "Giá của anytime-validity và trộn" vì thế khoảng **4×**.
- (ii) Khi $s^2/\mu^2=\mathbb E[D^2]/\mu_D^2$, đại lượng này *không phụ thuộc* $B$ miễn là $\lambda^*\le0.5$, tức là $B\le\mathbb E[D^2]/\mu_D$. Khi $B$ lớn hơn, $\lambda$ bị chặn ở $\lambda_{\max}$ và tốc độ tăng chỉ còn $\approx\lambda_{\max}\mu_D/B$ mỗi mẫu. Đây là cơ sở định lượng cho việc chọn Huber và clip $M$ (V1).


*Áp dụng cho EGC.* Với $\mu$ và $s^2$ tính cho $Z$ của *hệ kép*, power phụ thuộc vào phần $\Delta$, không phải $h$. Bộ nhớ càng mạnh thì $|\Delta|$ càng nhỏ và càng khó chứng nhận. Đây là hành vi mong muốn: khi bộ nhớ đã tốt, thêm cấu trúc ít giá trị dự đoán.

## 16.4 Tốc độ và lợi ích của hợp nhất

**Mệnh đề 9 (giảm tốc độ nhờ hợp nhất) [PHÁC THẢO].**

*Giả thiết.* $\mathcal X=[0,1]^d$, mật độ $p_X$ bị chặn trên và dưới, nhiễu dưới-Gauss. Đặt $f=g+r$, trong đó:

- $g(x)=\sum_{j\in A}g_j(x_j)$ với $|A|=a$ và $g_j$ thuộc lớp Hölder $\mathcal H^s([0,1])$;
- $r\in\mathcal H^s([0,1]^d)$ với $\|r\|_\infty\le\rho$.

*Ba sự kiện cổ điển (thừa nhận, không chứng minh lại):*

- (i) Ước lượng cộng tính tối ưu đạt $\mathbb E\|\hat g-g\|^2\lesssim a\,n^{-2s/(2s+1)}$ khi $r\equiv0$ [R101].
- (ii) Smoother phi tham số trên $d$ chiều đạt $\mathbb E\|\hat f-f\|^2\asymp n^{-2s/(2s+d)}$ (minimax trên $\mathcal H^s([0,1]^d)$).
- (iii) Nếu $\hat g$ có sai số $e_g$ và bộ nhớ ước lượng phần dư $f-\hat g$, thì sai số hệ kép $\lesssim e_g+\min\{\|f-\hat g\|^2_\infty,\ C(\|r\|,\|g-\hat g\|)\,n^{-2s/(2s+d)}\}$.

*Khẳng định.* Nếu G của EGC đạt được (i) trên $g$, thì sai số của hệ kép là
$$\lesssim a\,n^{-2s/(2s+1)}+\min\big\{\rho^2,\ n^{-2s/(2s+d)}\big\}.$$
Khi $\rho\to0$ (cấu trúc thấp chiều chiếm ưu thế), số hạng đầu chi phối và tốc độ là của bài toán một chiều. Sai số của bộ nhớ thuần vẫn $\asymp n^{-2s/(2s+d)}$.

*Bước còn thiếu để thành định lý:*

- (1) Chứng minh đường greedy cộng tính (SHAPE, cây 16 lá) đạt tốc độ (i). Cây 16 lá cố định *không* đạt được, nên cần số lá tăng theo n.
- (2) Phân tích tương tác giữa G và bộ nhớ, tương tự backfitting.
- (3) Ảnh hưởng của chứng nhận: chỉ thêm $O(\log(1/\alpha)/n_V)$ theo Mệnh đề 5, cần viết chặt.

*Kiểm chứng số:* J2.3 và J3.5 (H21).

**Mệnh đề 12 (lợi ích triệt tiêu ở hai đầu) [PHÁC THẢO; phần (b) là ĐỊNH LÝ].** Đặt $\mathrm{Gain}(n)=\mathbb E[R(u^0_n)-R(u_{{\rm out},n})]$.

- (a) Nếu với mọi ứng viên có thể có $n_V\,g^*\ll\log(|\mathcal C|/\alpha)$, thì xác suất chứng nhận $\to$ không đáng kể (Mệnh đề 5). Khi đó $\mathrm{Gain}(n)\le(R(u^0_n)-R^*)\Pr(\text{chứng nhận})+\alpha\cdot(\text{tổn thất tối đa})$, rất nhỏ.
- (b) Nếu bộ nhớ nhất quán, $R(u^0_n)\to R^*$, thì $\mathrm{Gain}(n)\le R(u^0_n)-R^*\to0$ (vì $R(u_{\rm out})\ge R^*$).

Vậy nếu Gain dương ở đâu đó thì nó có cực đại nội tại. Đây là dạng học máy của dự đoán Go-CLS "lợi ích hợp nhất lớn nhất ở lượng dữ liệu vừa phải". *Kiểm chứng:* H06, J2.3.

## 16.5 Liên hệ Go-CLS và các diễn giải

- **Tương ứng.** Bảng dưới ánh xạ các khái niệm Go-CLS [R69] sang EGC.

  | Go-CLS | EGC |
  |:--|:--|
  | Hồi hải mã (ghi nhớ từng ví dụ) | F (ngữ cảnh + bộ nhớ) |
  | Vỏ não học trò (chậm, tổng quát) | G |
  | Thầy (môi trường) có nhiễu với SNR | $P$ với $f$ và nhiễu |
  | Mức hợp nhất tối ưu theo SNR | Độ dài đoạn được chứng nhận |
  | Overfit khi hợp nhất toàn phần | Đường không cổng tệ hơn ở SNR thấp (H22) |
  | Amnesia phân bậc | Đường cong lesion (H11) |

- **Khác biệt.** Go-CLS giả định hệ thống "biết" mức tối ưu, và dùng early stopping theo lỗi tổng quát hóa thật. EGC *đo* bằng V với bảo đảm, nên bảo thủ hơn. Cái giá là power (Mệnh đề 5).
- **Conjecture 4 (xấp xỉ quy tắc tối ưu Go-CLS).** Trong mô hình thầy–trò tuyến tính với đầu vào Gauss, $N$ chiều, $P$ mẫu, và thư viện gồm các khối LIN trên tập con tọa độ ngẫu nhiên, thì
$$R(\text{EGC})-R(\text{Go-CLS tối ưu})=O\big(\sqrt{\log(1/\alpha)/n_V}\big).$$
Kiểm chứng: J3.6.
- **Diễn giải V-information [R99] (Nhận xét).** $\mathbb E[D^{\rm joint}]$ bằng mức giảm entropy dự đoán (với log-loss) khi thêm lớp hàm của $h$ vào hệ có $F$. Đó là "thông tin dùng được có điều kiện". Cổng chỉ hợp nhất khi thông tin dùng được có điều kiện dương với bằng chứng.
- **Diễn giải MDL.** Như V1. $\log$ e-value là số nats nén thêm trên V. $\gamma>0$ là "chi phí cố định" của một quy luật, gợi lại trực giác Baldwin (Ins-6).

## 16.6 Kết quả kế thừa khác từ V1 (tính vững, cross-fitting, phỏng đoán)



**Mệnh đề 6 (khối trên đặc trưng nhiễu thuần) [ĐỊNH LÝ].** Cho $\ell(y,\cdot)$ lồi. Giả sử $X_A\perp\!\!\!\perp(X_{-A},Y)$, $f$ chỉ phụ thuộc $X_{-A}$, và $h=h(X_A)$ khả tích. Khi đó với mọi $\eta$:
$$R(f+\eta h)\ \ge\ R(f+\eta\,\mathbb E[h]).$$

*Chứng minh.* Bất đẳng thức Jensen có điều kiện cho $\mathbb E[\ell(Y,f+\eta h(X_A))\mid X_{-A},Y]\ge\ell(Y,f+\eta\,\mathbb E[h(X_A)\mid X_{-A},Y])$. Vế phải bằng $\ell(Y,f+\eta\mathbb Eh)$ do tính độc lập. Lấy kỳ vọng hai vế. $\square$

*Hệ quả.* Nếu $f$ "bão hòa dịch hằng" ($\sup_c[R(f)-R(f+c)]\le\gamma$, điều mà khối CONST bảo đảm xấp xỉ), thì $H_0$ đúng cho mọi khối nhiễu. Một đoạn chỉ gồm khối nhiễu vì thế được chứng nhận với xác suất $\le$ mức kiểm định. *Giới hạn trung thực:* chứng nhận diễn ra ở mức *đoạn*. Một khối nhiễu nằm cùng đoạn với khối hữu ích có thể "đi nhờ"; quan sát sơ bộ cho thấy điều này xảy ra ở baseline mode trên Friedman. Lõi chứng nhận chỉ có giá trị giải thích ở mức đoạn, và trong V2, H19 (J2.7) kiểm tra điều này trên thực nghiệm.

**Mệnh đề 7 (witness của kiểm định sai đặc tả = gradient hàm) [ĐỊNH LÝ].** Cho $\mathcal H$ là RKHS với kernel đo được, bị chặn ($\sup_xk(x,x)=\kappa^2$), $\mathbb EY^2<\infty$ và $R(f)=\frac12\mathbb E(Y-f(X))^2$ trên $\mathcal H$. Khi đó $R$ khả vi Fréchet và
$$\nabla R(f)=-w_f,\quad w_f=\mathbb E[(Y-f(X))\,k(X,\cdot)],\qquad \|w_f\|_{\mathcal H}^2=\mathbb E[\varepsilon\varepsilon' k(X,X')]=\mathrm{MMR}(f),$$
trong đó $\varepsilon=Y-f(X)$ và $(X',\varepsilon')$ là bản sao độc lập. MMR là thống kê kiểm định moment điều kiện của [R45].

*Chứng minh.* $R(f+g)-R(f)=-\mathbb E[\varepsilon\,g(X)]+\frac12\mathbb Eg(X)^2$. Theo tính tái tạo $g(X)=\langle g,k(X,\cdot)\rangle$, nên $\mathbb E[\varepsilon g(X)]=\langle g,w_f\rangle$ (tích phân Bochner tồn tại vì $\|\varepsilon k(X,\cdot)\|\le|\varepsilon|\kappa$). Phần dư thỏa $\frac12\mathbb Eg^2\le\frac12\kappa^2\|g\|^2=o(\|g\|)$. Cuối cùng $\|w_f\|^2=\langle\mathbb E[\varepsilon k(X,\cdot)],\mathbb E[\varepsilon'k(X',\cdot)]\rangle=\mathbb E[\varepsilon\varepsilon'k(X,X')]$. $\square$

*Hệ quả cho học biểu diễn (hướng RWK, I11).* Bước gradient đi theo witness của bác bỏ. *Chọn kernel tối đa power* nghĩa là tối đa $\widehat{\mathrm{MMR}}/\widehat{\mathrm{sd}}$, tức là ưu tiên RKHS có gradient *chuẩn hóa* lớn nhất. *Chọn kernel tối đa gradient* thì ưu tiên $\widehat{\mathrm{MMR}}$ lớn nhất. Hai tiêu chí khác nhau khi phương sai khác nhau. Xếp hạng SNR trong ECL/EGC là phiên bản rời rạc của tiêu chí thứ nhất.

**Mệnh đề 8 (cross-fitting trung thực) [ĐỊNH LÝ cho $\eta$ cố định].** Với đường fold trung thực và $\eta$ cố định, với mọi $i\in I^{te}_k$:
$$\mathbb E[D_{c,i}\mid S_{I^{tr}_k}]=R(f^{(-k)})-R\big(f^{(-k)}+\eta\,\mathrm{clip}(h^{(k)}_c)\big),$$
vì $f^{(-k)}$ và $h^{(k)}_c$ đo được theo $S_{I^{tr}_k}$ còn $(x_i,y_i)$ độc lập với chúng. Với OOF "ngây thơ", tức là các bước trước fit trên toàn S, $\tilde u_i$ phụ thuộc $y_i$ nên đẳng thức không còn đúng. *Giới hạn:* (i) $\eta^*$ gộp làm phát sinh độ lạc quan $O(1/n_S)$; (ii) $\max_c$ vẫn lạc quan (winner's curse). Chính vì vậy V là bắt buộc.

**Nhận xét (diễn giải MDL, I24).** Với log-loss và cược trên tỉ số likelihood ($\lambda=1$), $\log W_m$ bằng hiệu độ dài mã prequential trên V giữa hai mô hình. Ngưỡng $\log(1/\alpha)$ nats là "giá mô tả" của một quyết định. Diễn giải này chỉ chính xác trong trường hợp đó.

**Các phỏng đoán của V1 (vẫn áp dụng cho G với F ≡ 0):**

- **Conjecture 1 (nhất quán).** Thư viện chứa họ trù mật trong $L^2(P_X)$ (GBLOCK, RFF), $\rho_V$ cố định, $\alpha_n\to0$ với $\log(1/\alpha_n)=o(n)$, $\gamma=0$, baseline mode. Khi đó $R(f_{\rm out})\to R^*$ theo xác suất. *Trở ngại:* tính nhất quán của đường greedy theo SNR, vì các kết quả của [R35] đòi hỏi điều kiện bước và dừng khác.
- **Conjecture 2 (giá của chứng nhận).** Ở chế độ monotone, khoảng cách risk giữa mô hình chứng nhận và đường S không chứng nhận giảm theo $\tilde O(n_V^{-1/2})$ (trong V2 không có job riêng; backlog).
- **Conjecture 3 (thích nghi cấu trúc thưa).** Với hàm cộng tính thưa và ít tương tác, họ additive đạt tốc độ oracle của mô hình cộng tính thưa, sai khác thừa số log.


*Áp dụng cho EGC.* Mệnh đề 8 (cross-fitting trung thực) áp dụng cho $D^{\rm joint}$ với bộ nhớ fold $W^{(k)}$ chỉ dựng trên $I^{tr}_k$. Đó là lý do mỗi fold có bộ nhớ riêng (15.4).

## 16.7 Ổn định và định danh

- **Định danh.** Phân rã $u=G+F$ *không* định danh duy nhất. Cùng một $u$ có thể đạt bởi nhiều cặp. EGC chọn phân rã theo thứ tự đề xuất và bằng chứng. Tuyên bố giải thích chỉ là "các khối này *được chứng nhận cải thiện* hệ kép", không phải "đây là cấu trúc thật". H19 kiểm tra mức trùng khớp trên dữ liệu tổng hợp.
- **Ổn định theo seed.** Chưa có kết quả lý thuyết. Smoke cho thấy số bước chứng nhận dao động 16–32 giữa seed. J2.7 đo ổn định của tập khối.

## 16.8 Độ phức tạp tính toán

| Thành phần | Thời gian | Bộ nhớ |
|:--|:--|:--|
| Bộ nhớ kernel (mỗi ngữ cảnh $m$ điểm) | $O(m^2d+m^3)$ (eigendecomposition, LOO cho mọi λ miễn phí) | $O(m^2)$ |
| Số ngữ cảnh | $K$ fold + S + refit $=K+2$ | — |
| Đề xuất mỗi bước | $\lvert\mathcal H\rvert\cdot K\cdot\big(C_{\rm fit}(n_{tr})+n_{te}n_{tr}\big)$ (nhân $W^{(k)}h$) | $O(n_{te}n_{tr})$ mỗi fold |
| Chứng nhận | $O(\log T\cdot n_V\lvert\Lambda\rvert)$ | $O(Tn_V)$ |
| Dự đoán $n_q$ điểm | $O(n_qn_Sd+Tn_qn_S)$ | — |
| Bộ nhớ TFM | Chi phí bằng $(K+2)\times$ lời gọi TFM mỗi lần đặt ngữ cảnh. Công thức Δ tổng quát cần thêm 1 lời gọi mỗi ứng viên; xấp xỉ tuyến tính hóa qua một lần "probe" là phương án J2.0 | GPU |

**Đo thực tế [ĐÃ KIỂM CHỨNG trên prototype].** EGC mất 3.1 s (n=500), 5.4 s (n=1000) và 10.4 s (n=2000), với d=15, trên 2 lõi CPU. Giới hạn thực tế của bộ nhớ kernel dense là khoảng $n_S\approx8000$ (ma trận 512 MB). Nyström hoặc TFM là bắt buộc cho n lớn hơn (J2.8).

# 17. Algorithm Pseudocode

```
ALGORITHM EGC.fit(X, y; α=0.05, γ=0, val_frac=0.4, K=3, T_max=32, β=0.5, novelty=True, seed)
  # ---------- 0. chia dữ liệu (một lần, trước mọi thứ)
  (S, V) ← random_split(X, y, test_size=val_frac, seed)
  loss ← Huber(δ = 1.345·1.4826·MAD(y_S))           # δ←1.345·max(sd,1e-6) nếu MAD=0
  f0 ← median(y_S)
  # ---------- 1. hệ nhanh trên S (không đọc V)
  MEM_S ← KernelMemory(X_S, y_S, seed, novelty)      # γ_k, λ (LOO), q05 từ S
  W_SS ← MEM_S.weights(X_S);  W_VS ← MEM_S.weights(X_V)
  u0_V ← f0 + W_VS (y_S − f0)                        # hệ tham chiếu: chỉ bộ nhớ
  # ---------- 2. proposal engine (chỉ S)
  folds ← KFold(K, shuffle, seed).split(S)
  for k in 1..K:
      MEM_k ← KernelMemory(X_S[tr_k], y_S[tr_k], seed, novelty)
      W_k   ← MEM_k.weights(X_S[te_k]);  G_tr_k ← f0;  G_te_k ← f0
  G_S ← f0;  path ← [];  curve ← [OOF_joint_risk()]
  for t in 1..T_max:
      cands ← []
      for spec in library(X_S, current residual)      # CONST, LIN, SHAPE(j), PAIR(j,k) — PAIR từ 6 SHAPE tốt nhất
          for k: h_k ← fit(spec, X_S[tr_k], clip(y−G_tr_k, ±δ)); H_k ← q995|h_k(tr)|
                 o_te ← clip(h_k(X_S[te_k]),±H_k); o_tr ← clip(h_k(X_S[tr_k]),±H_k)
                 Δ[te_k] ← o_te − W_k o_tr ; u_joint[te_k] ← G_te_k + W_k (y[tr_k] − G_tr_k)
                 g0[te_k] ← G_te_k ; hte[te_k] ← o_te
          η ← golden_search_[0,1] Σ loss(y, u_joint + η Δ);  if η = 0: continue
          D_joint ← loss(y,u_joint) − loss(y,u_joint+ηΔ) ; D_G ← loss(y,g0) − loss(y,g0+η hte)
          if mean(D_joint) ≤ γ: continue
          D_β ← (1−β) D_joint + β D_G ;  cands.append(spec, η, SNR = mean(D_β)/sd(D_β), fold blocks)
      if cands = ∅: break
      best ← argmax SNR
      for k: G_tr_k += η·o_tr ; G_te_k += η·o_te         # cập nhật đường fold trung thực
      h ← fit(best.spec, X_S, clip(y_S − G_S, ±δ)); H ← q995|h(X_S)|
      hS ← clip(h(X_S),±H);  hV ← clip(h(X_V),±H);  G_S += η hS
      incS_t ← η (hS − W_SS hS);  incV_t ← η (hV − W_VS hS)
      path.append(spec, h, H, η, hS);  curve.append(OOF_joint_risk())
  T ← argmin curve;  path ← path[:T]
  # ---------- 3. certification engine (ECL, baseline mode)
  C ← {1,2,4,…} ∩ [1,T) ∪ {T}
  for c in C:
      M_c ← q995 | Σ_{t≤c} incS_t |   ;  if M_c = 0: skip
      u_c_V ← u0_V + clip(Σ_{t≤c} incV_t, ±M_c)
      Z ← (loss(y_V,u0_V) − loss(y_V,u_c_V) − γ) / (δ M_c + γ)     # assert Z ≥ −1
      cert_c ← MixtureBettingEProcess(Λ).run(Z, log(|C|/α))
  ĉ ← argmin_{c: cert_c} mean loss(y_V, u_c_V)   ;  segments ← [(0, ĉ, M_ĉ)] hoặc ∅
  return model(f0, MEM_S, path[:ĉ], segments, certificate)

ALGORITHM EGC.predict(x; memory=True, path=False)
  W ← MEM_S.weights(x)                                 # gồm s(x) nếu novelty
  if not memory: return f0 + Σ_t η_t clip(h_t(x),±H_t)  # lesion: chỉ G
  u ← f0 + W (y_S − f0)
  for (a,b,M) in segments (hoặc (0,T,∞) nếu path): u += clip(Σ_{t=a+1..b} η_t (clip(h_t(x),±H_t) − W hS_t), ±M)
  return u

ALGORITHM EGC.refit(X, y)                              # không chứng nhận (H23)
  G ← median(y);  for each certified step (spec, η): h ← fit(spec, X, clip(y−G,±δ)); G += η clip(h,±H)
  MEM_rf ← KernelMemory(X, y − G, seed, novelty);  predict_refit(x) = G(x) + MEM_rf.weights(x)(y − G)
```

**Điều kiện dừng.** Đường S dừng khi không còn ứng viên có gain hệ kép dương, hoặc khi $t=T_{\max}$. Đường được cắt tại argmin của đường cong OOF hệ kép. Chứng nhận dừng sau khi duyệt hết $\mathcal C$ (baseline) hoặc ở lần thất bại đầu tiên (monotone).

**Khởi tạo.** $G=f_0$ (median). Bộ nhớ trên ngữ cảnh S với nhãn $y_S$, dùng bởi tham chiếu $u^0$.

# 18. Software Architecture

```
egc-research/
├── docs/                         # PDF + .md/.json/.yaml của bộ tài liệu V2
├── ecl/                          # package (bản tham chiếu: code/ecl)
│   ├── evalue.py                 # [V1] MixtureBettingEProcess, mức α
│   ├── losses.py                 # [V1] Huber, ClippedSquared, ClippedLog
│   ├── candidates.py             # [V1] Spec, make_block, base_library, pair_library
│   ├── core.py                   # [V1] ECL (engine chứng nhận _certify_path dùng chung)
│   ├── egc.py                    # [V2] KernelMemory (+ novelty), EGC (fit/predict/refit, lesion, path)
│   ├── memory_tfm.py             # [TODO J2.0] TFMMemory: cùng giao diện weights()/predict_residual()
│   └── certificate.py            # [TODO] schema JSON chứng nhận
├── bench/                        # [TODO] loaders (OpenML/TabArena), splits, baselines, runner
├── experiments/
│   ├── smoke.py                  # [V1]
│   ├── egc_selective.py          # [V2] E1–E3 (đã chạy; Phụ lục B)
│   ├── egc_stepcap.py            # [V2] theo dõi một yếu tố (H24)
│   └── jobs/J*.py                # [TODO] một tệp mỗi job, đọc EXPERIMENT_REGISTRY.json
├── tests/  test_evalue.py [V1]  test_egc.py [V2]  test_invariants.py [TODO]
├── configs/egc_default.yaml      # sinh từ EXECUTION_PLAN.yaml: defaults_egc
└── results/<job_id>/             # status.json, *.csv, certificate_*.json, log
```

**Giao diện bộ nhớ (bắt buộc cho mọi F).** Một lớp bộ nhớ phải có:

- `__init__(X_ctx, y_ctx, seed, familiarity)`: không được đọc gì ngoài ngữ cảnh.
- `weights(Xq)`: trả ma trận $(n_q\times n_{\rm ctx})$ cho bộ nhớ tuyến tính, *hoặc*
- `predict_residual(Xq, r_ctx)`: cho bộ nhớ phi tuyến (TFM).

`EGC` dùng `weights` nếu có. Nếu không, nó dùng công thức Δ tổng quát (15.3). Mọi tham số tự chọn (λ, γ_k, q05) phải tính từ ngữ cảnh.

**Lớp EGC.**

- *Constructor:* `EGC(alpha, gamma, mode, schedule, rho, val_frac, n_folds, max_steps, families, n_top_pair_features, h_quantile, m_quantile, beta, familiarity, random_state)`.
- *Thuộc tính sau fit:* `memory_`, `steps_`, `path_`, `segments_`, `certificate_`, `oof_curves_`, `family_`, `f0_`, `loss_`, `n_S_`, `n_V_`, `fit_time_`.
- *Phương thức:* `predict(X, refit=False, memory=True, path=None)`, `refit(X, y)`, `recertify(mode)` (kế thừa).

**Tính tất định.** Mọi nguồn ngẫu nhiên đi qua `random_state`: chia, fold, mẫu con γ_k, khối. Với TFM GPU, ghi nhận sai khác số học, dung sai 1e-5.

# 19. Implementation Specification

## 19.1 Hiện trạng bản tham chiếu (`code/`)

- **Đã có [ĐÃ KIỂM CHỨNG chạy được]:**
  - `KernelMemory` (chuẩn hóa theo S, γ_k theo median, λ theo LOO dạng đóng, cổng mới lạ);
  - `EGC` hồi quy: đường fold trung thực trên hệ kép, xếp hạng β, line search η, đường cong OOF hệ kép, cắt argmin, chứng nhận baseline/monotone qua `_certify_path` của ECL so với hệ chỉ-bộ-nhớ;
  - `predict` (lesion, path), `refit`;
  - `experiments/egc_selective.py`, `experiments/egc_stepcap.py` và kết quả JSON;
  - `tests/test_egc.py` (V2).
- **Còn thiếu (Coding Agent thực hiện, theo thứ tự ưu tiên):**
  1. `tests/test_invariants.py` cho EGC (19.4).
  2. Biến thể ablation (J2.2): `gate=False`, `crossfit="naive"`, `beta=0`, `familiarity=False` (đã có), `residual_gain="fixed"` (boosting lên bộ nhớ).
  3. Hạ tầng benchmark và dữ liệu thật (J1.5).
  4. `TFMMemory` (J2.0).
  5. Phân loại (J2.6, đặc tả 15.8).
  6. Nyström cho n > 8000 (J2.8).
  7. `certificate.py`.

## 19.2 Quy tắc số học

- Như V1: log-space, assert $Z\ge-1-10^{-9}$, golden-section 25 vòng, Huber δ dự phòng.
- **Bộ nhớ.** Dùng `eigh` của $K$ đối xứng. LOO: $1-H_{ii}$ chặn dưới $10^{-6}$. $\gamma_k$: median của khoảng cách bình phương *dương* trên mẫu con ≤ 500 điểm; chặn dưới $10^{-12}$. NaN → 0 sau chuẩn hóa (trung bình S).
- **Cổng mới lạ.** $q_{05}$ chặn dưới bởi số dương nhỏ nhất của float. $s(x)$ clip vào $[0,1]$.
- **Δ.** Tính bằng tích ma trận–vector với $W$ đã lưu. Không tính lại $(K+\lambda I)^{-1}$ mỗi ứng viên.

## 19.3 Trường hợp đặc biệt

| Trường hợp | Xử lý |
|:--|:--|
| $n<300$ | Cảnh báo: power rất thấp. Đầu ra thường bằng hệ chỉ-bộ-nhớ. Với kernel memory ở n nhỏ, cân nhắc TFM (Phát hiện 4) |
| $n_S>8000$ (kernel dense) | Bắt buộc Nyström hoặc TFM; báo lỗi nếu không có |
| $d$ lớn (> 200) | Cổng mới lạ kém thông tin (mật độ RBF). Ghi cảnh báo; dùng embedding TFM nếu có |
| Không bước nào được chứng nhận | Trả hệ chỉ-bộ-nhớ. Đây là hành vi đúng (ví dụ σ=4 trong smoke) |
| $M_c=0$ | Bỏ qua checkpoint (Mệnh đề 10a) |
| $y$ hằng | Trả $f_0$ |

## 19.4 Bất biến phải có test tự động

1. Thay $y_V$ bằng nhiễu không đổi `path_`, `family_`, hay tham số bộ nhớ ($\lambda,\gamma_k,q_{05}$): proposal và bộ nhớ không đọc V.
2. Hoán vị thứ tự V giữ nguyên `path_`.
3. $Z\ge-1$ trên 500 lần chạy ngẫu nhiên.
4. Cùng seed cho cùng `certificate_`.
5. Khi không có bước nào được chứng nhận, `predict(X)` trùng hệ chỉ-bộ-nhớ đến 1e-10.
6. `predict(memory=False)` không phụ thuộc $y_S$ ngoài qua G (kiểm tra bằng cách đổi $y_S$ sau fit). Đây là test cấu trúc lesion.
7. Với `familiarity=True`, tại điểm cách xa ngữ cảnh (đặc trưng = 100), `predict` = $f_0+\sum_{\rm đoạn}\mathrm{clip}(\sum\eta_t\,\mathrm{clip}(h_t,\pm H_t),\pm M)$ đến 1e-6 (Mệnh đề 11b).
8. Dưới null, false consolidation ≤ α + 3SE trên 200 lần chạy (J1.2).

# 20. Dataset & Benchmark Specification

## 20.1 Bộ sinh tổng hợp (định nghĩa chính xác)

Với mọi bộ: $X\sim\mathrm{Unif}[0,1]^d$ trừ khi ghi khác; nhiễu $\varepsilon\sim\mathcal N(0,\sigma^2)$; RMSE đo so với $f$ không nhiễu trên tập test mới gồm 10 000 điểm (trong vùng) và 4 000 điểm (ngoài vùng).

| Tên | Định nghĩa | Mục đích |
|:--|:--|:--|
| SYN-MIX | $d=15$; $f=3x_0+2\sin(2\pi x_1)+4(x_2-.5)^2+2.5\sin(2\pi x_3x_4)+2\exp(-4\sum_{j=5}^7(x_j-.5)^2)$; 7 đặc trưng nhiễu | Hỗn hợp: tuyến tính, đơn biến, tương tác, cục bộ 3 chiều (phần "bộ nhớ") |
| SYN-SHIFT | Như SYN-MIX, test ngoài vùng có $x_0\sim\mathrm{Unif}[1,1+\Delta]$, $\Delta\in\{0.25,0.5\}$ | Ngoại suy |
| SYN-NULL | $y\sim\mathcal N(0,1)$ độc lập $X$, $d=15$ | Tính hợp lệ |
| SYN-REDUND | $d=2$, $f=\sin(2\pi x_0)\cos(2\pi x_1)$, $n=2000$, $\sigma=0.3$ (bộ nhớ RBF gần tối ưu) | Mệnh đề 10: không chứng nhận dư thừa |
| SYN-ADD | $f=\sum_{j<5}g_j(x_j)$, $g_j\in\{x,\sin 2\pi x,(x-.5)^2,|x-.5|,\mathbb 1[x>.5]\}$, thêm $d-5$ đặc trưng nhiễu, $d\in\{5,20\}$ | Mệnh đề 9 |
| SYN-TS | Thầy–trò tuyến tính: $x\sim\mathcal N(0,I_N/N)$, $N=100$, $y=w^\top x+\varepsilon$, SNR $=\|w\|^2/\sigma^2$ | Đối chiếu Go-CLS (J3.6) |

## 20.2 Dữ liệu thật

- **J1.5 (sàng lọc, hồi quy):** concrete compressive strength, airfoil self-noise, energy efficiency, abalone, wine quality, california housing (lấy mẫu 5 000). Đều là bộ công khai trên OpenML/UCI. Agent phải ghi `openml_id` và hash dữ liệu vào registry trước khi chạy.
- **J2.1 / J3.2 (TabArena):** chọn *trước* 30 bộ (≈ 20 phát triển + ≈ 10 giữ lại) theo quy tắc cố định: hồi quy hoặc phân loại nhị phân, $n\le 50\,000$, $d\le 200$, chọn ngẫu nhiên với seed 2026 từ danh sách TabArena. Danh sách được đóng băng trong `bench/frozen_lists.json` *trước* J2.1.
- **J2.4 (dịch chuyển):** 4 bộ có cột miền tự nhiên (năm, vùng). Agent chọn trước theo tiêu chí: miền có ≥ 500 mẫu, tách train/test theo miền. Ưu tiên TableShift nếu cài được [R94].
- **J2.6 (phân loại):** 6 bộ nhị phân OpenML nhỏ (n ≤ 5 000), chọn trước.
- **Tiền xử lý:** chỉ fit trên phần huấn luyện. Biến phân loại one-hot nếu ≤ 20 mức, ngược lại mã hóa tần suất. NaN giữ nguyên cho khối cây; chuẩn hóa → 0 cho bộ nhớ.

# 21. Experimental Framework

**Nguyên tắc thưa và có chủ đích** (phản hồi của người dùng, áp dụng cho mọi job):

- Mỗi yếu tố ≤ 3 mức.
- Thay đổi one-factor-at-a-time (OFAT) từ mặc định.
- Số seed là mức tối thiểu đủ cho quyết định của job: 3–5 cho cơ chế; 200 cho tính hợp lệ, vì cần ước lượng tỉ lệ cỡ α.
- Không job nào được thêm cấu hình ngoài `config`. Mở rộng phải thành job mới có giả thuyết.

**Giao thức chung.**

- **Chia:** test độc lập (20% hoặc theo miền); phần còn lại đưa cho mọi phương pháp như nhau. EGC tự chia S/V *bên trong* phần huấn luyện. Baseline dùng toàn bộ phần huấn luyện.
- **Tuning:** EGC không tuning (mặc định cố định). Baseline dùng mặc định của thư viện. Trong J2.1 có thêm một biến thể "tuned" cho GBDT với cùng ngân sách 50 cấu hình ngẫu nhiên và CV 5-fold, báo cáo cả hai.
- **Thống kê:**
  - Mỗi bộ: trung bình ± CI 95% bootstrap qua split.
  - Nhiều bộ: Wilcoxon signed-rank cặp, hiệu chỉnh Holm; effect size = trung vị chênh lệch tương đối và tỉ lệ thắng.
  - "Tệ hơn có ý nghĩa" = CI 95% của chênh lệch hoàn toàn trên 0.
- **Tính hợp lệ:** tỉ lệ ước lượng trên ≥ 200 lần chạy, ngưỡng α + 3·SE.
- **Chống rò rỉ:**
  - Bất biến 19.4 chạy trong CI.
  - Không thông số nào của bộ nhớ hay đề xuất đọc V hoặc test.
  - LLM (J2.5) chỉ thấy tên cột và S.
  - Danh sách dữ liệu đóng băng trước khi chạy.
- **Đo chi phí:** wall-time từng giai đoạn; đỉnh bộ nhớ (`tracemalloc`/`/usr/bin/time -v`).
- **Tái lập:** seed cố định; ghi `git_commit`, phiên bản thư viện, hash dữ liệu vào `status.json`.
- **Thiết kế để bác bỏ:**
  - J1.2 (null và dư thừa) và J3.1 (đối kháng) tấn công tính hợp lệ.
  - J1.3 với σ cao và J2.2 (no_gate) tấn công tuyên bố "cổng cần thiết".
  - J3.2 (giữ lại) tấn công tuyên bố thực tiễn.
  - J3.4 bắt buộc báo cáo nơi EGC thua.

# 22. Experiment Job Specifications

Có 23 job. Tệp máy đọc là `EXPERIMENT_REGISTRY.json`; trường `triggers` được sinh tự động là đảo của `depends`.

### Đợt 1 — Fundamental Validation & Screening

**J1.1 — Tính hợp lệ của e-process (kế thừa V1)**

- *Mục tiêu khoa học:* Xác nhận Lemma 1 / Định lý 1 cho engine chứng nhận dùng chung; mọi job sau dựa vào nó.
- *Hypothesis:* H01; *Dependencies:* không
- *Phương pháp:* tests/test_evalue.py + 2 bộ sinh null bổ sung (Beta lệch, rời rạc 3 điểm).
- *Dataset:* Z tổng hợp: 6 bộ sinh null E[Z]=0, 1 bộ sinh thay thế (mean 0.05, sd 0.3). *Baseline:* Không.
- *Configuration (thưa):* `alpha=[0.05], reps=2000, horizon=1000`
- *Metrics:* anytime_rejection_rate, median_stopping_time; *Tài nguyên:* < 5 phút CPU; *Outputs:* results/J1.1/rejection_rates.json
- *Success:* Mọi null: rate ≤ α + 3·SE; power ≥ 0.9. *Failure:* Bất kỳ rate nào vượt ngưỡng.
- *Go/No-Go:* G0. *Kích hoạt:* J1.2

**J1.2 — FWER của cổng hợp nhất (joint gate)**

- *Mục tiêu khoa học:* Kiểm tra Định lý 6 (cổng trên hệ kép) đầu-cuối: không có 'hợp nhất sai' quá α, kể cả khi bộ nhớ đã giải thích hết tín hiệu.
- *Hypothesis:* H02, H03; *Dependencies:* J1.1
- *Phương pháp:* Chạy EGC; mỗi đoạn được chứng nhận được đánh giá bằng risk hệ kép trên N_pop = 20000 điểm độc lập.
- *Dataset:* SYN-NULL (y ⟂ x); SYN-REDUND (f trơn 2 chiều, n lớn: bộ nhớ đủ tốt, khối hợp nhất dư thừa). *Baseline:* Không.
- *Configuration (thưa):* `n=[500, 2000], seeds_null=200, seeds_redund=100, alpha=0.05`
- *Metrics:* false_consolidation_rate, n_certified_steps; *Tài nguyên:* ≈ 6 CPU-giờ; *Outputs:* results/J1.2/fwer.csv
- *Success:* false_consolidation_rate ≤ α + 3·SE ở mọi cấu hình. *Failure:* Vượt ngưỡng ở bất kỳ cấu hình nào.
- *Go/No-Go:* G1a — FAIL → dừng Đợt 2; sửa rò rỉ S/V hoặc định nghĩa H0 của hệ kép. *Kích hoạt:* J1.3, J1.4, J1.5, J1.6

**J1.3 — Quét khả năng dự đoán (Go-CLS)**

- *Mục tiêu khoa học:* Kiểm tra dự đoán lõi: cổng hợp nhất nhiều hơn khi thế giới dự đoán được, ít hơn khi nhiễu; hợp nhất toàn phần (không cổng) có hại ở SNR thấp.
- *Hypothesis:* H05, H11, H22; *Dependencies:* J1.2
- *Phương pháp:* SYN-MIX với ba mức nhiễu; đo số bước được chứng nhận, gain so với memory-only, tổn hại khi 'cắt bỏ' bộ nhớ (lesion), và đường đi không cổng.
- *Dataset:* SYN-MIX (d=15), n=1000. *Baseline:* Memory-only; EGC-path (không cổng).
- *Configuration (thưa):* `sigma=[0.5, 1.0, 4.0], seeds=5`
- *Metrics:* n_certified_steps, rmse_in_support, rmse_extrapolation, lesion_damage; *Tài nguyên:* ≈ 1 CPU-giờ; *Outputs:* results/J1.3/predictability.csv
- *Success:* Số bước chứng nhận giảm đơn điệu theo σ; ở σ=4 EGC ≤ EGC-path về RMSE. *Failure:* Không đơn điệu, hoặc cổng không khác đường không cổng ở σ=4.
- *Go/No-Go:* G1b — FAIL → bỏ khung Go-CLS khỏi tuyên bố khoa học, giữ EGC như phương pháp kỹ thuật. *Kích hoạt:* J1.7, J2.3, J2.7

**J1.4 — Cổng mới lạ (novelty gating) và ngoại suy**

- *Mục tiêu khoa học:* Đo đóng góp của việc làm mờ bộ nhớ ngoài vùng quen thuộc vào sai số ngoại suy.
- *Hypothesis:* H08, H23; *Dependencies:* J1.2
- *Phương pháp:* OFAT: familiarity on/off; hai mức dịch chuyển x0. Ghi sai số trong vùng và ngoài vùng.
- *Dataset:* SYN-MIX, SYN-SHIFT (x0 ∈ [1, 1.25] và [1, 1.5]). *Baseline:* EGC familiarity=False; ECL-v1; HGB.
- *Configuration (thưa):* `familiarity=[True, False], shift=[0.25, 0.5], n=[2000], seeds=5`
- *Metrics:* rmse_in_support, rmse_extrapolation; *Tài nguyên:* ≈ 1 CPU-giờ; *Outputs:* results/J1.4/novelty.csv
- *Success:* familiarity=True giảm RMSE ngoại suy ≥ 10% và không làm tệ RMSE trong vùng > 2%. *Failure:* Không cải thiện ngoại suy, hoặc tổn hại trong vùng > 2%.
- *Go/No-Go:* Không chặn; quyết định mặc định familiarity. *Kích hoạt:* J2.1, J2.2, J2.4

**J1.5 — Sàng lọc trên dữ liệu thật nhỏ**

- *Mục tiêu khoa học:* Quyết định có đáng chạy benchmark lớn: EGC (bộ nhớ kernel) so với memory-only, HGB, ECL-v1.
- *Hypothesis:* H04, H10; *Dependencies:* J1.2
- *Phương pháp:* 6 bộ hồi quy OpenML nhỏ–vừa; 5 lần chia ngẫu nhiên 80/20; cấu hình mặc định, không tuning.
- *Dataset:* concrete, airfoil, energy-efficiency, abalone, wine-quality, california-housing (lấy mẫu 5000). *Baseline:* Memory-only (cùng kernel), HGB mặc định, ECL-v1 refit, Ridge.
- *Configuration (thưa):* `splits=5`
- *Metrics:* rmse, rank, n_certified_steps, fit_time; *Tài nguyên:* ≈ 4 CPU-giờ; *Outputs:* results/J1.5/screen.csv
- *Success:* EGC ≥ memory-only trên 6/6 (không tệ hơn có ý nghĩa) và không tệ hơn HGB > 10% trên ≥ 4/6. *Failure:* Tệ hơn memory-only có ý nghĩa ở bất kỳ bộ nào (vi phạm H04), hoặc tệ hơn HGB > 10% trên đa số.
- *Go/No-Go:* G1c. *Kích hoạt:* J2.0, J2.2, J2.3, J2.4, J2.6

**J1.6 — Tiêu chí xếp hạng đề xuất (β)**

- *Mục tiêu khoa học:* Xác định trọng số giữa gain hệ kép và gain của G đứng riêng khi xếp hạng khối.
- *Hypothesis:* H07; *Dependencies:* J1.2
- *Phương pháp:* OFAT β; đo RMSE trong vùng, ngoại suy, số bước.
- *Dataset:* SYN-MIX, SYN-SHIFT. *Baseline:* Lẫn nhau.
- *Configuration (thưa):* `beta=[0.0, 0.5, 1.0], n=[2000], seeds=5`
- *Metrics:* rmse_in_support, rmse_extrapolation, n_certified_steps; *Tài nguyên:* ≈ 1 CPU-giờ; *Outputs:* results/J1.6/beta.csv
- *Success:* β=0.5 không thua β=0 trong vùng và tốt hơn ngoài vùng. *Failure:* β=0 thắng cả hai → bỏ thành phần β (đơn giản hóa).
- *Go/No-Go:* Không chặn; quyết định mặc định β. *Kích hoạt:* J2.1, J2.2

**J1.7 — Đường cong lesion có phân bậc**

- *Mục tiêu khoa học:* Kiểm tra 'amnesia có phân bậc' (Go-CLS): tổn hại khi bỏ bộ nhớ phụ thuộc vào phần đã hợp nhất.
- *Hypothesis:* H11; *Dependencies:* J1.3
- *Phương pháp:* Với mô hình của J1.3, bỏ bộ nhớ sau k bước hợp nhất, k ∈ {0, T/2, T}; đo tổn hại.
- *Dataset:* Như J1.3. *Baseline:* Không.
- *Configuration (thưa):* `k=['0', 'T/2', 'T']`
- *Metrics:* lesion_damage; *Tài nguyên:* < 0.5 CPU-giờ (tái dùng mô hình J1.3); *Outputs:* results/J1.7/lesion.csv
- *Success:* Tổn hại giảm theo k ở σ thấp; gần như phẳng ở σ cao. *Failure:* Không có cấu trúc phân bậc.
- *Go/No-Go:* Không chặn. *Kích hoạt:* J3.6

### Đợt 2 — Method Development & Large-scale Validation

**J2.0 — Tích hợp bộ nhớ TFM (TabPFN-2.5 / TabICLv2)**

- *Mục tiêu khoa học:* Thay bộ nhớ kernel bằng mô hình nền tảng in-context; kiểm tra tương đương khi G=hằng số.
- *Hypothesis:* H12; *Dependencies:* J1.5
- *Phương pháp:* Bộ nhớ F(x | ngữ cảnh S, y−G). Kiểm thử: với 0 bước hợp nhất, EGC-TFM phải trùng TFM gốc (sai khác số học).
- *Dataset:* 3 bộ của J1.5. *Baseline:* TFM gốc.
- *Configuration (thưa):* `memory=['tabpfn-2.5', 'tabicl-v2']`
- *Metrics:* max_abs_diff_vs_tfm, fit_time; *Tài nguyên:* ≈ 2 GPU-giờ (hoặc ≈ 10 CPU-giờ với n ≤ 3000); *Outputs:* results/J2.0/integration.json
- *Success:* Sai khác ≤ 1e-4 khi G=hằng; pipeline chạy được n ≤ 10000. *Failure:* Không tái lập được TFM gốc hoặc chi phí > 10× TFM.
- *Go/No-Go:* G1d. *Kích hoạt:* J2.1, J2.8

**J2.1 — EGC-TFM so với TFM trên tập con TabArena**

- *Mục tiêu khoa học:* Kiểm tra tuyên bố thực tiễn chính: hợp nhất có chứng nhận không bao giờ làm tệ hơn TFM và đôi khi cải thiện.
- *Hypothesis:* H12, H13; *Dependencies:* J2.0, J1.4, J1.6
- *Phương pháp:* Tập con hồi quy + phân loại nhị phân; 3 vùng cỡ mẫu (lấy mẫu con); giao thức TabArena.
- *Dataset:* ≈ 20 bộ TabArena (chọn trước, đóng băng trong registry). *Baseline:* TFM (cùng loại), HGB/CatBoost mặc định, ECL-v1, memory-only kernel.
- *Configuration (thưa):* `n_regime=[500, 2000, 10000], splits=3`
- *Metrics:* rmse_or_logloss, win_rate_vs_tfm, significant_losses, n_certified_steps; *Tài nguyên:* ≈ 40 GPU-giờ; *Outputs:* results/J2.1/tabarena.csv
- *Success:* 0 trường hợp tệ hơn TFM có ý nghĩa; cải thiện có ý nghĩa trên ≥ 20% bộ. *Failure:* Có trường hợp tệ hơn có ý nghĩa, hoặc < 5% cải thiện.
- *Go/No-Go:* G2. *Kích hoạt:* J2.5, J3.2

**J2.2 — Ablation thành phần**

- *Mục tiêu khoa học:* Mỗi thành phần phải có đóng góp không âm.
- *Hypothesis:* H14, H24; *Dependencies:* J1.4, J1.5, J1.6
- *Phương pháp:* OFAT từ mặc định: tắt chứng nhận (đường không cổng); cross-fit naive; xếp hạng chỉ hệ kép (β=0); tắt novelty; không refit.
- *Dataset:* 6 bộ J1.5 + SYN-MIX. *Baseline:* EGC mặc định.
- *Configuration (thưa):* `variant=['no_gate', 'naive_oof', 'beta0', 'no_novelty', 'no_refit'], splits=3`
- *Metrics:* rmse, rmse_extrapolation, n_certified_steps; *Tài nguyên:* ≈ 6 CPU-giờ; *Outputs:* results/J2.2/ablation.csv
- *Success:* Không biến thể nào thắng mặc định có ý nghĩa. *Failure:* Một biến thể đơn giản hơn thắng ổn định → thay mặc định.
- *Go/No-Go:* Không chặn. *Kích hoạt:* J3.1, J3.2

**J2.3 — Thang cỡ mẫu: gain cực đại ở n vừa**

- *Mục tiêu khoa học:* Kiểm tra dự đoán Go-CLS/lý thuyết tốc độ: lợi ích hợp nhất so với bộ nhớ thuần lớn nhất ở n vừa.
- *Hypothesis:* H06, H21; *Dependencies:* J1.3, J1.5
- *Phương pháp:* SYN-MIX và SYN-ADD (cộng tính thấp chiều + nhiễu chiều cao); 3 mức n.
- *Dataset:* SYN-MIX, SYN-ADD. *Baseline:* Memory-only; ECL-v1.
- *Configuration (thưa):* `n=[300, 1000, 5000], seeds=5`
- *Metrics:* rmse, gain_vs_memory, log_log_slope; *Tài nguyên:* ≈ 4 CPU-giờ; *Outputs:* results/J2.3/scaling.csv
- *Success:* gain_vs_memory có cực đại trong miền; độ dốc log-log của EGC dốc hơn memory-only trên SYN-ADD. *Failure:* gain đơn điệu, hoặc độ dốc không khác.
- *Go/No-Go:* Không chặn. *Kích hoạt:* J3.2, J3.5, J3.6

**J2.4 — Dịch chuyển phân phối trên dữ liệu thật**

- *Mục tiêu khoa học:* Cấu trúc đã hợp nhất có bền vững hơn bộ nhớ khi phân phối dịch chuyển không?
- *Hypothesis:* H09, H15; *Dependencies:* J1.4, J1.5
- *Phương pháp:* Chia theo biến/nhóm (train một miền, test miền khác) trên bộ có biến miền tự nhiên.
- *Dataset:* 4 bộ có cột miền (ví dụ năm, vùng địa lý) chọn trước; TableShift nếu cài được. *Baseline:* Memory-only, HGB, ECL-v1, EGC-lesion (chỉ G).
- *Configuration (thưa):* `splits=3`
- *Metrics:* rmse_ood, rmse_id, ood_gap; *Tài nguyên:* ≈ 4 CPU-giờ; *Outputs:* results/J2.4/shift.csv
- *Success:* EGC có ood_gap nhỏ hơn memory-only trên ≥ 3/4. *Failure:* Không khác hoặc tệ hơn.
- *Go/No-Go:* Không chặn; kết quả vào Mục 27/29. *Kích hoạt:* J3.4

**J2.5 — Khối đề xuất bởi LLM qua cổng (tùy chọn)**

- *Mục tiêu khoa học:* Cổng chứng nhận có ngăn được overfitting của đặc trưng/chương trình do LLM sinh không?
- *Hypothesis:* H16, H17; *Dependencies:* J2.1
- *Phương pháp:* LLM sinh ≤ 20 chương trình đặc trưng mỗi bộ chỉ từ S + mô tả cột; so sánh: thêm thẳng (kiểu 'giữ nếu CV tốt hơn') vs qua cổng EGC.
- *Dataset:* 6 bộ có tên cột có nghĩa. *Baseline:* Không LLM; LLM không cổng.
- *Configuration (thưa):* `proposer=['none', 'llm_ungated', 'llm_gated'], splits=3`
- *Metrics:* rmse, n_llm_blocks_certified, test_minus_val_gap; *Tài nguyên:* ≈ 3 CPU-giờ + chi phí API LLM (≈ 6×20 lời gọi); *Outputs:* results/J2.5/llm.csv
- *Success:* llm_gated ≥ none; llm_ungated có test_minus_val_gap lớn hơn llm_gated. *Failure:* llm_gated thua none, hoặc không khác llm_ungated.
- *Go/No-Go:* Không chặn; chỉ chạy nếu G2 PASS. *Kích hoạt:* —

**J2.6 — EGC cho phân loại**

- *Mục tiêu khoa học:* Mở rộng sang log-loss (bộ nhớ trên logit).
- *Hypothesis:* H18; *Dependencies:* J1.5
- *Phương pháp:* Bộ nhớ kernel trên phần dư gradient log-loss; chứng nhận bằng log-loss bị cắt.
- *Dataset:* 6 bộ phân loại nhị phân OpenML nhỏ. *Baseline:* Memory-only, HGB, LogReg, ECL-v1.
- *Configuration (thưa):* `splits=5`
- *Metrics:* logloss, auc, n_certified_steps; *Tài nguyên:* ≈ 3 CPU-giờ; *Outputs:* results/J2.6/clf.csv
- *Success:* EGC ≥ memory-only trên 6/6. *Failure:* Thua memory-only có ý nghĩa.
- *Go/No-Go:* Không chặn. *Kích hoạt:* —

**J2.7 — Khôi phục cấu trúc đã hợp nhất**

- *Mục tiêu khoa học:* Lõi G có tương ứng với thành phần thật của f không (giá trị giải thích)?
- *Hypothesis:* H19; *Dependencies:* J1.3
- *Phương pháp:* So sánh khối được chứng nhận với các thành phần thật của SYN-MIX.
- *Dataset:* SYN-MIX, n ∈ {1000, 5000}. *Baseline:* ECL-v1, EBM (nếu cài được).
- *Configuration (thưa):* `n=[1000, 5000], seeds=10`
- *Metrics:* precision_components, recall_components; *Tài nguyên:* ≈ 2 CPU-giờ; *Outputs:* results/J2.7/recovery.csv
- *Success:* precision ≥ 0.9. *Failure:* precision < 0.7.
- *Go/No-Go:* Không chặn. *Kích hoạt:* —

**J2.8 — Hồ sơ chi phí tính toán**

- *Mục tiêu khoa học:* Đo thời gian/bộ nhớ theo n và d cho bộ nhớ kernel và TFM.
- *Hypothesis:* H20; *Dependencies:* J2.0
- *Phương pháp:* Đo wall-time từng giai đoạn.
- *Dataset:* SYN-MIX. *Baseline:* HGB, TFM.
- *Configuration (thưa):* `n=[1000, 5000, 20000], d=[15]`
- *Metrics:* fit_time, peak_memory; *Tài nguyên:* ≈ 2 CPU-giờ + 1 GPU-giờ; *Outputs:* results/J2.8/cost.csv
- *Success:* n=20000 chạy được trong < 30 phút (bộ nhớ Nyström/TFM). *Failure:* Không chạy được n=20000.
- *Go/No-Go:* Không chặn. *Kích hoạt:* —

### Đợt 3 — Scientific Confirmation & Publication-level Evaluation

**J3.1 — Kiểm thử đối kháng tính hợp lệ**

- *Mục tiêu khoa học:* Tìm phản ví dụ cho bảo đảm: đuôi nặng, ngoại lai, trùng lặp hàng, rò rỉ.
- *Hypothesis:* H02, H03; *Dependencies:* J2.2
- *Phương pháp:* Null khó: phần dư đuôi nặng, nhóm phụ thuộc (vi phạm i.i.d. – ghi nhận là ngoài phạm vi), hàng trùng giữa S và V.
- *Dataset:* SYN-NULL biến thể. *Baseline:* Không.
- *Configuration (thưa):* `variant=['heavy_tail', 'duplicates', 'grouped'], seeds=200`
- *Metrics:* false_consolidation_rate; *Tài nguyên:* ≈ 4 CPU-giờ; *Outputs:* results/J3.1/adversarial.csv
- *Success:* ≤ α + 3·SE cho các biến thể i.i.d.; vi phạm ở 'grouped' được tài liệu hóa. *Failure:* Vượt ngưỡng ở biến thể i.i.d.
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.7

**J3.2 — Xác nhận đăng ký trước (preregistered)**

- *Mục tiêu khoa học:* Tái kiểm tuyên bố trên bộ dữ liệu chưa từng dùng khi phát triển.
- *Hypothesis:* H04, H12, H13; *Dependencies:* J2.1, J2.2, J2.3
- *Phương pháp:* Đóng băng code + cấu hình; chạy một lần trên tập giữ lại.
- *Dataset:* ≈ 10 bộ TabArena giữ lại (chọn trước J2.1). *Baseline:* Như J2.1.
- *Configuration (thưa):* `splits=3`
- *Metrics:* rmse_or_logloss, win_rate_vs_tfm, significant_losses; *Tài nguyên:* ≈ 20 GPU-giờ; *Outputs:* results/J3.2/confirm.csv
- *Success:* Tuyên bố J2.1 lặp lại. *Failure:* Không lặp lại → thu hẹp tuyên bố.
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.3, J3.4

**J3.3 — Gói tái lập**

- *Mục tiêu khoa học:* Chạy lại toàn bộ bảng chính từ sạch.
- *Hypothesis:* —; *Dependencies:* J3.2
- *Phương pháp:* Container + seed cố định; 2 máy.
- *Dataset:* Tất cả. *Baseline:* —
- *Configuration (thưa):* `—`
- *Metrics:* max_abs_diff_tables; *Tài nguyên:* ≈ 10 CPU-giờ; *Outputs:* results/J3.3/repro.json
- *Success:* Sai khác bảng ≤ 1e-6 (CPU) hoặc trong dao động seed (GPU). *Failure:* Không tái lập.
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.7

**J3.4 — Phân tích thất bại**

- *Mục tiêu khoa học:* Khi nào EGC không giúp và vì sao.
- *Hypothesis:* —; *Dependencies:* J3.2, J2.4
- *Phương pháp:* Phân rã: không có cấu trúc thấp chiều; V quá nhỏ; thư viện khối thiếu; bộ nhớ đã tối ưu.
- *Dataset:* Các bộ thua/hòa ở J2.1, J3.2. *Baseline:* —
- *Configuration (thưa):* `—`
- *Metrics:* failure_attribution; *Tài nguyên:* ≈ 2 CPU-giờ; *Outputs:* results/J3.4/failures.md
- *Success:* Mỗi thất bại có nguyên nhân được kiểm chứng. *Failure:* —
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.7

**J3.5 — Kiểm tra số cho Mệnh đề giảm tốc độ (rate relief)**

- *Mục tiêu khoa học:* Ước lượng độ dốc học theo n cho thành phần cộng tính so với bộ nhớ thuần.
- *Hypothesis:* H21; *Dependencies:* J2.3
- *Phương pháp:* SYN-ADD với d ∈ {5, 20}; 4 mức n; hồi quy log-log.
- *Dataset:* SYN-ADD. *Baseline:* Memory-only.
- *Configuration (thưa):* `d=[5, 20], n=[500, 1000, 2000, 4000], seeds=5`
- *Metrics:* log_log_slope; *Tài nguyên:* ≈ 3 CPU-giờ; *Outputs:* results/J3.5/rates.csv
- *Success:* Độ dốc EGC ít phụ thuộc d; memory-only xấu đi rõ theo d. *Failure:* Không khác biệt.
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.7

**J3.6 — Đối chiếu dự đoán Go-CLS**

- *Mục tiêu khoa học:* Kiểm tra định lượng các dự đoán của Sun et al. (2023) trên hệ học máy: overfit do hợp nhất toàn phần, amnesia phân bậc.
- *Hypothesis:* H11, H22; *Dependencies:* J1.7, J2.3
- *Phương pháp:* Mô hình thầy–trò tuyến tính như bài gốc (bộ nhớ kernel thay mạng Hopfield), quét SNR × n thưa.
- *Dataset:* SYN-TS (teacher–student tuyến tính có nhiễu). *Baseline:* Hợp nhất toàn phần; không hợp nhất.
- *Configuration (thưa):* `snr=[0.25, 1, 4], n=[200, 1000], seeds=10`
- *Metrics:* generalization_error, consolidated_fraction; *Tài nguyên:* ≈ 2 CPU-giờ; *Outputs:* results/J3.6/gocls.csv
- *Success:* Hợp nhất có cổng xấp xỉ quy tắc tối ưu của Go-CLS (sai khác ≤ 10%). *Failure:* Không xấp xỉ.
- *Go/No-Go:* Vào G3. *Kích hoạt:* J3.7

**J3.7 — Kiểm toán tuyên bố và báo cáo**

- *Mục tiêu khoa học:* Mỗi tuyên bố trong Mục 29 phải gắn job + kết quả.
- *Hypothesis:* —; *Dependencies:* J3.1, J3.3, J3.4, J3.5, J3.6
- *Phương pháp:* Đối chiếu bảng tuyên bố với results/.
- *Dataset:* — *Baseline:* —
- *Configuration (thưa):* `—`
- *Metrics:* claims_supported; *Tài nguyên:* —; *Outputs:* results/J3.7/claims_audit.md
- *Success:* 100% tuyên bố có bằng chứng. *Failure:* Bỏ tuyên bố không có bằng chứng.
- *Go/No-Go:* G3. *Kích hoạt:* —


# 23. Experiment Dependency Graph

![Đồ thị phụ thuộc: các nút viền đậm nằm trên đường găng; hình thoi là gate.](EXPERIMENT_DEPENDENCY_GRAPH.png)

| Mức | Job có thể chạy song song khi dependency xong |
|:--:|:-----------------------------------------------|
| 0 | J1.1 |
| 1 | J1.2 |
| 2 | J1.3, J1.4, J1.5, J1.6 |
| 3 | J1.7, J2.0, J2.2, J2.3, J2.4, J2.6, J2.7 |
| 4 | J2.1, J2.8, J3.1, J3.5, J3.6 |
| 5 | J2.5, J3.2 |
| 6 | J3.3, J3.4 |
| 7 | J3.7 |

Đường găng (critical path): **J1.1 → J1.2 → J1.5 → J2.0 → J2.1 → J3.2 → J3.3 → J3.7**.

# 24. Go/No-Go Gates

| Gate | Sau job | Điều kiện PASS | Hành động khi FAIL |
|:--|:--|:--------------------------|:--------------------------|
| G0 | J1.1 | Mọi rate null ≤ α+3SE | Dừng tất cả; sửa evalue.py |
| G1a | J1.2 | False-consolidation ≤ α+3SE ở mọi cấu hình (null và redund) | Dừng Đợt 2; sửa rò rỉ S/V hoặc H0 hệ kép; chạy lại J1.1–J1.2 |
| G1b | J1.3 | Số bước chứng nhận giảm đơn điệu theo σ và EGC ≤ EGC-path ở σ=4 | Bỏ khung Go-CLS khỏi tuyên bố khoa học (J3.6 hủy); giữ EGC như phương pháp kỹ thuật |
| G1c | J1.5 | EGC ≥ memory-only 6/6 và không tệ hơn HGB > 10% trên ≥ 4/6 | Nếu vi phạm H04: dừng, sửa. Nếu chỉ thua HGB: vẫn chạy J2.0 (TFM thay kernel) nhưng ưu tiên D20/D21 |
| G1d | J2.0 | EGC-TFM tái lập TFM khi G=hằng (≤ 1e-4), chi phí ≤ 10× TFM | Dùng bộ nhớ kernel trong J2.1; thu hẹp tuyên bố |
| G2 | J2.1 | H12 support | Thu hẹp tuyên bố thực tiễn; J2.5 không chạy; J3.2 chỉ xác nhận tuyên bố hẹp |
| G3 | J3.1, J3.2, J3.3, J3.7 | Tái lập 100%, không vi phạm α, kết quả lặp lại trên tập giữ lại | Không công bố |

**Quy tắc.** Một gate FAIL hủy mọi job hạ nguồn chưa chạy. Agent ghi lý do và thực hiện `fail_action`. Không có job nào được "chạy thử cho biết" khi gate thượng nguồn FAIL.

# 25. Parallel Execution Strategy

- **Kích hoạt theo sự kiện:** một job chạy ngay khi mọi dependency DONE và gate tương ứng PASS, không chờ hết đợt. Ví dụ: J1.5 PASS (G1c) thì J2.0, J2.6 khởi chạy ngay dù J1.3 và J1.7 còn chạy.
- **Làn song song** (bảng Mục 23):
  - Mức 2: J1.3, J1.4, J1.5, J1.6 chạy song song (≈ 7 CPU-giờ tổng).
  - Mức 3: 7 job song song.
  - GPU chỉ cần cho J2.0, J2.1, J2.8, J3.2. Các job CPU khác chạy song song với chúng.
- **Đường găng:** J1.1 → J1.2 → J1.5 → J2.0 → J2.1 → J3.2 → J3.3 → J3.7. Ưu tiên tài nguyên cho đường này. J2.0 (tích hợp TFM) là rủi ro kỹ thuật lớn nhất, nên bắt đầu viết code `TFMMemory` ngay từ Đợt 1 (không chạy) để không chặn.
- **Hủy sớm:**
  - G1b FAIL hủy J3.6.
  - G2 FAIL hủy J2.5.
  - H04 bị vi phạm ở J1.5 thì dừng toàn bộ để sửa.
- **Ngân sách ước tính:** ≈ 85 CPU-giờ và ≈ 65 GPU-giờ. Với 2 lõi CPU, Đợt 1 mất khoảng 1 ngày.

# 26. Ablation & Stress-test Plans

**Ablation (J2.2; OFAT từ mặc định).**

| Biến thể | Câu hỏi | Kỳ vọng nếu thành phần có giá trị |
|:--|:--|:--|
| no_gate (đường không cổng) | Cổng có cần không? | Mặc định tốt hơn ở σ cao; ngang ở σ thấp |
| naive_oof | Cross-fit trung thực có cần? | Mặc định có độ lạc quan nhỏ hơn |
| beta0 | Thành phần $D^G$ có cần? | Mặc định ngoại suy tốt hơn |
| no_novelty | Cổng mới lạ có cần? | Mặc định ngoại suy tốt hơn |
| no_refit | Refit có cần? | Mặc định tốt hơn |
| residual_gain=fixed | Δ = h − Wh có khác gain phần dư cố định? | Mặc định ít khối dư thừa hơn (SYN-REDUND) |

**Stress test.**

- **Đuôi nặng:** nhiễu Student-t (3).
- **Ngoại lai:** 2% nhãn × 10.
- **Trùng hàng giữa S và V:** phát hiện rò rỉ.
- **Nhóm phụ thuộc:** vi phạm i.i.d. Ghi nhận là ngoài phạm vi; mục tiêu là đo mức vi phạm.
- **d lớn:** 200 đặc trưng nhiễu thêm.
- **n rất nhỏ:** 150.
- **Đặc trưng hằng hoặc trùng lặp.**
- **y gần hằng.**

Mỗi stress test báo cáo false consolidation (nếu null) hoặc RMSE so với mặc định.

**Độ nhạy (thưa).** Chỉ cho α ∈ {0.01, 0.05, 0.2} và val_frac ∈ {0.25, 0.4} trên 3 bộ J1.5. Không quét lưới.

# 27. Potential Failure Modes

| Chế độ thất bại | Dấu hiệu | Nguyên nhân khả dĩ | Phản ứng |
|:--|:--|:--|:--|
| Bộ nhớ yếu làm mốc yếu | EGC ≈ memory ≪ HGB (đã thấy ở n=500) | Kernel RBF isotropic ở d lớn, n nhỏ | TFM làm F (J2.0); D20, D21 |
| Bộ nhớ quá mạnh | 0 bước chứng nhận trên đa số bộ | TFM đã nắm cấu trúc; $\lvert\Delta\rvert$ nhỏ | Báo cáo trung thực; giá trị chuyển sang "giải thích" (G nhỏ nhưng đúng) |
| Ngoại suy vẫn kém | RMSE ngoài vùng > ECL-v1 (đã thấy) | Khối SHAPE hằng ngoài miền; bộ nhớ hút tín hiệu tuyến tính | Tăng ưu tiên LIN/PROJ; β; H24 |
| Power thấp | Ít bước dù có tín hiệu | $n_V$ nhỏ, Bonferroni theo checkpoint | Monotone mode; betting mạnh hơn (V1 D17) |
| Vi phạm hợp lệ | False consolidation > α | Bộ nhớ hoặc ngưỡng đọc V; trùng hàng | Dừng; sửa (G1a) |
| Chi phí | n > 8 000 không chạy | Kernel dense | Nyström, TFM |
| Refit đảo kết quả | Refit tệ hơn S-only | Cấu trúc học trên S không chuyển sang S∪V | Báo cáo bản S-only làm chính |
| Khung Go-CLS không đúng | Không đơn điệu theo σ | Cổng đo "power" chứ không đo "khả năng dự đoán" | Bỏ tuyên bố khoa học (G1b) |

# 28. Alternative Research Directions

**Hướng đột phá dự phòng.**

- **B1 — EGC liên tục (I07 + I42 + D25).** E-process chạy liên tục trên luồng dữ liệu. Hợp nhất khi có bằng chứng, *giải hợp nhất* khi bằng chứng đảo chiều. Đây là phiên bản học máy đầy đủ của CLS: tránh quên và thích nghi với drift có bảo đảm. *Kích hoạt:* sau G3, hoặc nếu G2 FAIL nhưng G1a/G1b PASS (giá trị khoa học còn nguyên).
- **B2 — Khám phá khoa học có cổng (I05 + I49 + D13, D24).** LLM hoặc tìm kiếm ký hiệu đề xuất phương trình; EGC chứng nhận trên hệ kép với bộ nhớ TFM. *Kích hoạt:* J2.5 support.
- **B3 — Lý thuyết hệ kép (I17 + I45 + Mệnh đề 9, 12).** Định lý tốc độ đầy đủ, cận PAC-Bayes nén cho G, quy tắc hợp nhất tối ưu so với Go-CLS. *Kích hoạt:* J2.3 và J3.5 support.

**Danh sách đầy đủ các hướng phát triển và thí nghiệm** (mỗi hướng trả lời đủ 6 câu hỏi của prompt):

| ID | Hướng phát triển / thí nghiệm | Giả thuyết | Trạng thái |
|:--|:---------------------------|:----------------|:----------------|
| D01 | Validity của engine chứng nhận | H01 | J1.1 |
| D02 | FWER của cổng hợp nhất | H02, H03 | J1.2 |
| D03 | Dự đoán Go-CLS: hợp nhất theo khả năng dự đoán | H05, H22 | J1.3 |
| D04 | Cổng mới lạ | H08 | J1.4 |
| D05 | Sàng lọc dữ liệu thật | H04, H10 | J1.5 |
| D06 | Tiêu chí xếp hạng β | H07 | J1.6 |
| D07 | Amnesia phân bậc | H11 | J1.7 |
| D08 | Bộ nhớ TFM | H12 | J2.0 |
| D09 | EGC-TFM trên TabArena | H12, H13 | J2.1 |
| D10 | Ablation | H14, H24 | J2.2 |
| D11 | Thang cỡ mẫu | H06, H21 | J2.3 |
| D12 | Dịch chuyển thật | H09, H15 | J2.4 |
| D13 | Khối LLM qua cổng | H16, H17 | J2.5 |
| D14 | Phân loại | H18 | J2.6 |
| D15 | Khôi phục cấu trúc | H19 | J2.7 |
| D16 | Bộ nhớ không gian thứ hạng | RMSE giảm trên bộ lệch | backlog: J1.5 cho thấy thua HGB do đặc trưng lệch |
| D17 | Cổng bất biến đa môi trường + chứng nhận dưới shift | ICP-gate giảm ood_gap | backlog: H09 refute hoặc H15 support |
| D18 | Chọn ngữ cảnh / nén bộ nhớ sau hợp nhất | Giữ RMSE với 30% ngữ cảnh | backlog: J2.8 FAIL |
| D19 | Switching tiền định thay cổng cứng | Switch ≥ EGC | backlog: J3.6 cho thấy cổng nhị phân xa quy tắc tối ưu |
| D20 | Replay / chứng nhận chủ động | Nhiều bước hơn ở n=500 | backlog: H10 refute ở n nhỏ (đã thấy trong smoke n=500) |
| D21 | Metric bộ nhớ học từ G (RFM/witness) | Bộ nhớ thích nghi tốt hơn | backlog: J1.5 cho thấy bộ nhớ kernel là nút cổ chai |
| D22 | UQ: conformal + martingale posterior | Coverage đúng | backlog: sau G2 |
| D23 | Khối multi-index / tương tác do bộ nhớ gợi ý | Thêm bước chứng nhận | backlog: J3.4 quy thất bại cho thư viện thiếu |
| D24 | Khối ký hiệu/thứ nguyên; sàng lọc hoán vị | Khôi phục phương trình | backlog: H19 support |
| D25 | Học liên tục và giải hợp nhất khi drift | Không quên có ý nghĩa | backlog: sau G3 |
| D26 | Kiểm toán SOTA bằng e-values | Tỉ lệ tuyên bố không đứng vững | backlog: độc lập, bất kỳ lúc nào |
| D27 | Cổng đối xứng | Phát hiện đối xứng tổng hợp | backlog: H19 support |
| D28 | E-process vs selective inference | Power | backlog: sau J2.5 |
| D29 | Ngân sách mô tả cho agent / cận nén | Cận không rỗng cho G | backlog: sau G2 |
| D30 | Predictive coding nhiều tầng | 3 tầng > 2 tầng | backlog: thấp |
| D31 | Khối thô hóa (RG) | Bộ có nhóm đặc trưng | backlog: thấp |
| D32 | Thị trường đề xuất theo của cải | Phân bổ tự động ≥ đều | backlog: J2.5 support |

**D01. Validity của engine chứng nhận.** (1) *Tại sao:* Mọi tuyên bố dựa vào Lemma 1. (2) *Kiểm chứng:* H01. (3) *Ủng hộ nếu:* rate ≤ α. (4) *Bác bỏ nếu:* rate > α. (5) *Học được:* Engine đúng/sai. (6) *Ảnh hưởng tiếp theo:* Mở khóa mọi job. — *J1.1*

**D02. FWER của cổng hợp nhất.** (1) *Tại sao:* Hệ kép thêm phụ thuộc mới (bộ nhớ fit trên S). (2) *Kiểm chứng:* H02, H03. (3) *Ủng hộ nếu:* ≤ α. (4) *Bác bỏ nếu:* > α. (5) *Học được:* Định lý 6 có đúng đầu-cuối không. (6) *Ảnh hưởng tiếp theo:* G1a. — *J1.2*

**D03. Dự đoán Go-CLS: hợp nhất theo khả năng dự đoán.** (1) *Tại sao:* Lõi khoa học của V2. (2) *Kiểm chứng:* H05, H22. (3) *Ủng hộ nếu:* Đơn điệu theo σ; cổng thắng không cổng ở σ cao. (4) *Bác bỏ nếu:* Không. (5) *Học được:* E-process có là 'tín hiệu khả năng dự đoán' không. (6) *Ảnh hưởng tiếp theo:* G1b; J3.6. — *J1.3*

**D04. Cổng mới lạ.** (1) *Tại sao:* Smoke cho thấy bộ nhớ không co ngoài vùng. (2) *Kiểm chứng:* H08. (3) *Ủng hộ nếu:* Ngoại suy tốt hơn ≥ 10%. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Phân vai nội/ngoại suy. (6) *Ảnh hưởng tiếp theo:* Mặc định. — *J1.4*

**D05. Sàng lọc dữ liệu thật.** (1) *Tại sao:* Không chạy benchmark lớn nếu kém rõ. (2) *Kiểm chứng:* H04, H10. (3) *Ủng hộ nếu:* Đạt G1c. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Kernel memory có đủ làm nền. (6) *Ảnh hưởng tiếp theo:* J2.0. — *J1.5*

**D06. Tiêu chí xếp hạng β.** (1) *Tại sao:* Gain hệ kép đơn thuần có thể chọn khối bù cho bộ nhớ. (2) *Kiểm chứng:* H07. (3) *Ủng hộ nếu:* β=0.5 tốt hơn ngoài vùng. (4) *Bác bỏ nếu:* β=0 thắng. (5) *Học được:* Thiên vị trong đề xuất. (6) *Ảnh hưởng tiếp theo:* Mặc định. — *J1.6*

**D07. Amnesia phân bậc.** (1) *Tại sao:* Dự đoán định tính của CLS. (2) *Kiểm chứng:* H11. (3) *Ủng hộ nếu:* Phân bậc. (4) *Bác bỏ nếu:* Phẳng. (5) *Học được:* Diễn giải. (6) *Ảnh hưởng tiếp theo:* J3.6. — *J1.7*

**D08. Bộ nhớ TFM.** (1) *Tại sao:* TFM là SOTA tabular (TabPFN-2.5, TabICLv2). (2) *Kiểm chứng:* H12. (3) *Ủng hộ nếu:* Tái lập TFM khi G=hằng. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Kỹ thuật tích hợp. (6) *Ảnh hưởng tiếp theo:* G1d. — *J2.0*

**D09. EGC-TFM trên TabArena.** (1) *Tại sao:* Tuyên bố thực tiễn chính. (2) *Kiểm chứng:* H12, H13. (3) *Ủng hộ nếu:* 0 thua, ≥ 20% thắng. (4) *Bác bỏ nếu:* Có thua. (5) *Học được:* Giá trị trên SOTA. (6) *Ảnh hưởng tiếp theo:* G2. — *J2.1*

**D10. Ablation.** (1) *Tại sao:* Mỗi thành phần phải có lý do. (2) *Kiểm chứng:* H14, H24. (3) *Ủng hộ nếu:* Đóng góp ≥ 0. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Đơn giản hóa. (6) *Ảnh hưởng tiếp theo:* Phiên bản cuối. — *J2.2*

**D11. Thang cỡ mẫu.** (1) *Tại sao:* Go-CLS: gain lớn nhất ở dữ liệu vừa. (2) *Kiểm chứng:* H06, H21. (3) *Ủng hộ nếu:* Cực đại nội tại. (4) *Bác bỏ nếu:* Đơn điệu. (5) *Học được:* Vùng áp dụng. (6) *Ảnh hưởng tiếp theo:* J3.5. — *J2.3*

**D12. Dịch chuyển thật.** (1) *Tại sao:* Ngoại suy là lợi thế lý thuyết. (2) *Kiểm chứng:* H09, H15. (3) *Ủng hộ nếu:* ≥ 3/4. (4) *Bác bỏ nếu:* ≤ 1/4. (5) *Học được:* Giá trị ngoài phân phối. (6) *Ảnh hưởng tiếp theo:* Mục 29. — *J2.4*

**D13. Khối LLM qua cổng.** (1) *Tại sao:* LLM-driven discovery đang bùng nổ nhưng overfit tìm kiếm. (2) *Kiểm chứng:* H16, H17. (3) *Ủng hộ nếu:* Gated ≥ none; ungated overfit. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Cổng cho khám phá tự động. (6) *Ảnh hưởng tiếp theo:* Hướng đột phá B2. — *J2.5*

**D14. Phân loại.** (1) *Tại sao:* Phạm vi. (2) *Kiểm chứng:* H18. (3) *Ủng hộ nếu:* 6/6. (4) *Bác bỏ nếu:* Thua. (5) *Học được:* Mở rộng. (6) *Ảnh hưởng tiếp theo:* J2.1. — *J2.6*

**D15. Khôi phục cấu trúc.** (1) *Tại sao:* Giá trị giải thích. (2) *Kiểm chứng:* H19. (3) *Ủng hộ nếu:* precision ≥ 0.9. (4) *Bác bỏ nếu:* < 0.7. (5) *Học được:* G là quy luật?. (6) *Ảnh hưởng tiếp theo:* Mục 29. — *J2.7*

**D16. Bộ nhớ không gian thứ hạng.** (1) *Tại sao:* Bền với ngoại lai. (2) *Kiểm chứng:* RMSE giảm trên bộ lệch. (3) *Ủng hộ nếu:* Thắng ≥ 3/6. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Metric của bộ nhớ. (6) *Ảnh hưởng tiếp theo:* Mặc định mới. — *backlog: J1.5 cho thấy thua HGB do đặc trưng lệch*

**D17. Cổng bất biến đa môi trường + chứng nhận dưới shift.** (1) *Tại sao:* Quy luật cục bộ không nên hợp nhất. (2) *Kiểm chứng:* ICP-gate giảm ood_gap. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Hợp nhất nhân quả. (6) *Ảnh hưởng tiếp theo:* EGC-causal. — *backlog: H09 refute hoặc H15 support*

**D18. Chọn ngữ cảnh / nén bộ nhớ sau hợp nhất.** (1) *Tại sao:* Mở rộng n. (2) *Kiểm chứng:* Giữ RMSE với 30% ngữ cảnh. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Bộ nhớ hiệu quả. (6) *Ảnh hưởng tiếp theo:* n lớn. — *backlog: J2.8 FAIL*

**D19. Switching tiền định thay cổng cứng.** (1) *Tại sao:* Cổng nhị phân thô. (2) *Kiểm chứng:* Switch ≥ EGC. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Liên tục hóa. (6) *Ảnh hưởng tiếp theo:* EGC-soft. — *backlog: J3.6 cho thấy cổng nhị phân xa quy tắc tối ưu*

**D20. Replay / chứng nhận chủ động.** (1) *Tại sao:* n nhỏ. (2) *Kiểm chứng:* Nhiều bước hơn ở n=500. (3) *Ủng hộ nếu:* +30% bước. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Giải pháp cho vùng n nhỏ. (6) *Ảnh hưởng tiếp theo:* EGC-small. — *backlog: H10 refute ở n nhỏ (đã thấy trong smoke n=500)*

**D21. Metric bộ nhớ học từ G (RFM/witness).** (1) *Tại sao:* Bộ nhớ isotropic yếu ở d lớn. (2) *Kiểm chứng:* Bộ nhớ thích nghi tốt hơn. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Đồng tiến hóa F và G. (6) *Ảnh hưởng tiếp theo:* EGC v2.1. — *backlog: J1.5 cho thấy bộ nhớ kernel là nút cổ chai*

**D22. UQ: conformal + martingale posterior.** (1) *Tại sao:* Cần khoảng dự đoán. (2) *Kiểm chứng:* Coverage đúng. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* UQ phân rã. (6) *Ảnh hưởng tiếp theo:* EGC-UQ. — *backlog: sau G2*

**D23. Khối multi-index / tương tác do bộ nhớ gợi ý.** (1) *Tại sao:* Thư viện thiếu. (2) *Kiểm chứng:* Thêm bước chứng nhận. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Thư viện tốt hơn. (6) *Ảnh hưởng tiếp theo:* EGC v2.1. — *backlog: J3.4 quy thất bại cho thư viện thiếu*

**D24. Khối ký hiệu/thứ nguyên; sàng lọc hoán vị.** (1) *Tại sao:* Khám phá phương trình. (2) *Kiểm chứng:* Khôi phục phương trình. (3) *Ủng hộ nếu:* ≥ 50% bài đơn giản. (4) *Bác bỏ nếu:* < 20%. (5) *Học được:* EGC cho khoa học. (6) *Ảnh hưởng tiếp theo:* EGC-symbolic. — *backlog: H19 support*

**D25. Học liên tục và giải hợp nhất khi drift.** (1) *Tại sao:* CLS gốc là về tránh can nhiễu. (2) *Kiểm chứng:* Không quên có ý nghĩa. (3) *Ủng hộ nếu:* 0. (4) *Bác bỏ nếu:* Có. (5) *Học được:* Mở rộng. (6) *Ảnh hưởng tiếp theo:* EGC-CL. — *backlog: sau G3*

**D26. Kiểm toán SOTA bằng e-values.** (1) *Tại sao:* Overtuning. (2) *Kiểm chứng:* Tỉ lệ tuyên bố không đứng vững. (3) *Ủng hộ nếu:* —. (4) *Bác bỏ nếu:* —. (5) *Học được:* Cộng đồng. (6) *Ảnh hưởng tiếp theo:* Công cụ. — *backlog: độc lập, bất kỳ lúc nào*

**D27. Cổng đối xứng.** (1) *Tại sao:* Inductive bias mạnh. (2) *Kiểm chứng:* Phát hiện đối xứng tổng hợp. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Mở rộng thư viện. (6) *Ảnh hưởng tiếp theo:* —. — *backlog: H19 support*

**D28. E-process vs selective inference.** (1) *Tại sao:* So sánh hai trường phái. (2) *Kiểm chứng:* Power. (3) *Ủng hộ nếu:* —. (4) *Bác bỏ nếu:* —. (5) *Học được:* Đánh đổi. (6) *Ảnh hưởng tiếp theo:* Bài lý thuyết. — *backlog: sau J2.5*

**D29. Ngân sách mô tả cho agent / cận nén.** (1) *Tại sao:* Bertran–Roth–Wu 2026; Lotfi et al. 2024. (2) *Kiểm chứng:* Cận không rỗng cho G. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Hai loại bảo đảm. (6) *Ảnh hưởng tiếp theo:* Lý thuyết. — *backlog: sau G2*

**D30. Predictive coding nhiều tầng.** (1) *Tại sao:* Tổng quát hóa kiến trúc. (2) *Kiểm chứng:* 3 tầng > 2 tầng. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* —. (6) *Ảnh hưởng tiếp theo:* —. — *backlog: thấp*

**D31. Khối thô hóa (RG).** (1) *Tại sao:* Đa thang. (2) *Kiểm chứng:* Bộ có nhóm đặc trưng. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* —. (6) *Ảnh hưởng tiếp theo:* —. — *backlog: thấp*

**D32. Thị trường đề xuất theo của cải.** (1) *Tại sao:* Nhiều nguồn đề xuất. (2) *Kiểm chứng:* Phân bổ tự động ≥ đều. (3) *Ủng hộ nếu:* Có. (4) *Bác bỏ nếu:* Không. (5) *Học được:* Kinh tế học bằng chứng. (6) *Ảnh hưởng tiếp theo:* —. — *backlog: J2.5 support*


# 29. Publication-level Scientific Claims

| # | Tuyên bố | Trạng thái hiện tại | Bằng chứng cần để công bố | Job |
|:--|:--|:--|:--|:--|
| C1 | Cổng hợp nhất kiểm soát lỗi ở mức α (Định lý 6) | [ĐỊNH LÝ]; smoke 0/30 | FWER thực nghiệm ≤ α + 3SE, kể cả SYN-REDUND và đối kháng | J1.2, J3.1 |
| C2 | Cấu trúc dư thừa so với bộ nhớ không được chứng nhận (Mệnh đề 10) | [ĐỊNH LÝ] | Khác biệt so với residual_gain=fixed trên SYN-REDUND | J1.2, J2.2 |
| C3 | Lượng hợp nhất tự điều chỉnh theo khả năng dự đoán; hợp nhất toàn phần overfit ở SNR thấp | [SƠ BỘ] (3 seed) | 3 mức σ × 5 seed; đối chiếu Go-CLS | J1.3, J3.6 |
| C4 | EGC-TFM không bao giờ tệ hơn TFM có ý nghĩa và cải thiện trên ≥ 20% bộ | [GIẢ THUYẾT] | TabArena phát triển + giữ lại | J2.1, J3.2 |
| C5 | Cổng mới lạ cải thiện ngoại suy | [SƠ BỘ, lẫn lộn] (7%) | ≥ 10% trên SYN-SHIFT và dịch chuyển thật | J1.4, J2.4 |
| C6 | Lợi ích lớn nhất ở n vừa | [PHÁC THẢO] + [SƠ BỘ] | Cực đại nội tại | J2.3 |
| C7 | Tốc độ học thấp chiều nhờ hợp nhất | [PHÁC THẢO] | Độ dốc log-log | J3.5 |

**Những gì KHÔNG tuyên bố:**

- EGC vượt SOTA nói chung.
- Bảo đảm cho bản refit.
- Bảo đảm dưới dịch chuyển phân phối.
- Phân rã G + F là "cấu trúc thật".

# 30. References

Ký hiệu ‡ = tham chiếu chuẩn đã biết, chưa kiểm tra lại trực tuyến trong phiên này. Mọi tham chiếu không có ‡ đã được kiểm tra trên trang arXiv/DOI. [R01–R68] kế thừa từ V1; [R69–R110] bổ sung trong khảo sát V2.

[R01] Grinsztajn, L., Oyallon, E., Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? NeurIPS 2022 (Datasets & Benchmarks). <https://arxiv.org/abs/2207.08815>

[R02] Erickson, N., Purucker, L., Tschalzev, A., Holzmüller, D., Desai, P. M., Salinas, D., Hutter, F. (2025). TabArena: A Living Benchmark for Machine Learning on Tabular Data. NeurIPS 2025 (Datasets & Benchmarks). <https://arxiv.org/abs/2506.16791>

[R03] Hollmann, N., Müller, S., Purucker, L., et al. (2025). Accurate predictions on small data with a tabular foundation model. Nature 637, 319–326. <https://doi.org/10.1038/s41586-024-08328-6>

[R04] Radhakrishnan, A., Beaglehole, D., Pandit, P., Belkin, M. (2022/2024). Mechanism of feature learning in deep fully connected networks and kernel machines that recursively learn features. arXiv:2212.13881 (bản công bố: Science, 2024). <https://arxiv.org/abs/2212.13881>

[R05] Beaglehole, D., Holzmüller, D., Radhakrishnan, A., Belkin, M. (2025). xRFM: Accurate, scalable, and interpretable feature learning models for tabular data. ICLR 2026. <https://arxiv.org/abs/2508.10053>

[R06] Hines, O. J., Hines, C. L. (2026). ScoreStop: Gradient-based early stopping using functional score tests. arXiv:2606.02740. <https://arxiv.org/abs/2606.02740>

[R07] Amoukou, S. I., Mishra, S., Veloso, M. (2026). Correcting Split Selection in Online Decision Trees via Anytime-Valid Inference. ICML 2026. <https://arxiv.org/abs/2605.31239>

[R08] Sommer, E., Schulte, R., Deubner, S., Kobialka, J., Rügamer, D. (2026). Towards E-Value Based Stopping Rules for Bayesian Deep Ensembles. OPTIMAL Workshop, AISTATS 2026. <https://arxiv.org/abs/2604.18089>

[R09] Wang, Z., Zhu, J., He, Y., Yin, Q., Li, X. (2026). Pay Once, Certify Every Round: Anytime-Valid Verdicts for Self-Improving Programs. arXiv:2611.41181. <https://arxiv.org/abs/2611.41181>

[R10] (2026). Prequential E-Values for Selected-GP Near-Optimality Certificates. arXiv:2609.39123. <https://arxiv.org/abs/2609.39123>

[R11] Thomas, P. S., Castro da Silva, B., Barto, A. G., Giguere, S., Brun, Y., Brunskill, E. (2019). Preventing undesirable behavior of intelligent machines. Science 366, 999–1004. <https://doi.org/10.1126/science.aag3311>

[R12] Thomas, P. S., Theocharous, G., Ghavamzadeh, M. (2015). High Confidence Policy Improvement. ICML 2015, PMLR 37:2380–2388. <https://proceedings.mlr.press/v37/thomas15.html>

[R13] Hothorn, T., Hornik, K., Zeileis, A. (2006). Unbiased recursive partitioning: A conditional inference framework. Journal of Computational and Graphical Statistics 15(3). <https://doi.org/10.1198/106186006X133933>

[R14] Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O., Roth, A. (2015). The reusable holdout: Preserving validity in adaptive data analysis. Science 349; và Generalization in adaptive data analysis and holdout reuse, NeurIPS 2015. <https://arxiv.org/abs/1506.02629>

[R15] Blum, A., Hardt, M. (2015). The Ladder: A reliable leaderboard for machine learning competitions. ICML 2015. ‡

[R16] Choe, Y. J., Ramdas, A. (2024). Comparing sequential forecasters. Operations Research. <https://doi.org/10.1287/opre.2021.0792>

[R17] Waudby-Smith, I., Ramdas, A. (2024). Estimating means of bounded random variables by betting. Journal of the Royal Statistical Society Series B (discussion paper). <https://arxiv.org/abs/2010.09686>

[R18] Xu, Z., Ramdas, A. (2024). Online multiple testing with e-values. AISTATS 2024, PMLR 238:3997–4005. <https://proceedings.mlr.press/v238/xu24a.html>

[R19] Ramdas, A., Grünwald, P., Vovk, V., Shafer, G. (2023). Game-theoretic statistics and safe anytime-valid inference. Statistical Science 38(4). ‡

[R20] Shafer, G., Vovk, V. (2019). Game-Theoretic Foundations for Probability and Finance. Wiley. ‡

[R21] Vovk, V., Wang, R. (2021). E-values: Calibration, combination and applications. Annals of Statistics 49(3). ‡

[R22] Grünwald, P., de Heide, R., Koolen, W. (2024). Safe testing. Journal of the Royal Statistical Society Series B (discussion paper). ‡

[R23] Wasserman, L., Ramdas, A., Balakrishnan, S. (2020). Universal inference. PNAS 117(29). ‡

[R24] Howard, S. R., Ramdas, A., McAuliffe, J., Sekhon, J. (2021). Time-uniform, nonparametric, nonasymptotic confidence sequences. Annals of Statistics 49(2). ‡

[R25] Ville, J. (1939). Étude critique de la notion de collectif. Gauthier-Villars, Paris. ‡

[R26] Westfall, P. H., Krishen, A. (2001). Optimally weighted, fixed sequence and gatekeeper multiple testing procedures. Journal of Statistical Planning and Inference 99(1), 25–40. (Fixed-sequence: Maurer, Hothorn, Lehmacher, 1995.) <https://doi.org/10.1016/S0378-3758(01)00077-5>

[R27] Bousquet, O., Daniely, A., Kaplan, H., Mansour, Y., Moran, S., Stemmer, U. (2022). Monotone Learning. COLT 2022, PMLR 178:842–866. <https://proceedings.mlr.press/v178/bousquet22a.html>

[R28] Viering, T. J., Mey, A., Loog, M. (2020). Making Learners (More) Monotone. IDA 2020, LNCS 12080:535–547. <https://doi.org/10.1007/978-3-030-44584-3_42>

[R29] Viering, T., Loog, M. (2023). The shape of learning curves: a review. IEEE Transactions on Pattern Analysis and Machine Intelligence. ‡

[R30] Liu, J., Bai, Y., Jiang, G., Chen, T., Wang, H. (2020). Understanding Why Neural Networks Generalize Well Through GSNR of Parameters. ICLR 2020. <https://arxiv.org/abs/2001.07384>

[R31] Mahsereci, M., Balles, L., Lassner, C., Hennig, P. (2017). Early Stopping without a Validation Set. arXiv:1703.09580. <https://arxiv.org/abs/1703.09580>

[R32] Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. Annals of Statistics 29(5). ‡

[R33] Mason, L., Baxter, J., Bartlett, P., Frean, M. (2000). Boosting algorithms as gradient descent. NIPS 12. ‡

[R34] Bühlmann, P., Hothorn, T. (2007). Boosting algorithms: Regularization, prediction and model fitting. Statistical Science 22(4). ‡

[R35] Zhang, T., Yu, B. (2005). Boosting with early stopping: Convergence and consistency. Annals of Statistics 33(4). ‡

[R36] Raskutti, G., Wainwright, M. J., Yu, B. (2014). Early stopping and non-parametric regression: An optimal data-dependent stopping rule. JMLR 15. ‡

[R37] Chen, T., Guestrin, C. (2016). XGBoost: A scalable tree boosting system. KDD 2016. ‡

[R38] Ke, G., et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 2017. ‡

[R39] Prokhorenkova, L., et al. (2018). CatBoost: Unbiased boosting with categorical features. NeurIPS 2018. ‡

[R40] Breiman, L. (2001). Random forests. Machine Learning 45. ‡

[R41] Lou, Y., Caruana, R., Gehrke, J., Hooker, G. (2013). Accurate intelligible models with pairwise interactions. KDD 2013. ‡

[R42] Nori, H., Jenkins, S., Koch, P., Caruana, R. (2019). InterpretML: A unified framework for machine learning interpretability. arXiv:1909.09223. ‡

[R43] Friedman, J. H. (1991). Multivariate adaptive regression splines. Annals of Statistics 19(1). ‡

[R44] Huber, P. J. (1964). Robust estimation of a location parameter. Annals of Mathematical Statistics 35(1). ‡

[R45] Muandet, K., Jitkrittum, W., Kübler, J. (2020). Kernel conditional moment test via maximum moment restriction. UAI 2020. ‡

[R46] Gretton, A., Borgwardt, K., Rasch, M., Schölkopf, B., Smola, A. (2012). A kernel two-sample test. JMLR 13. ‡

[R47] Liu, F., Xu, W., Lu, J., Zhang, G., Gretton, A., Sutherland, D. J. (2020). Learning deep kernels for non-parametric two-sample tests. ICML 2020. ‡

[R48] Shah, R. D., Peters, J. (2020). The hardness of conditional independence testing and the generalised covariance measure. Annals of Statistics 48(3). ‡

[R49] Barber, R. F., Candès, E. J. (2015). Controlling the false discovery rate via knockoffs. Annals of Statistics 43(5). ‡

[R50] Meinshausen, N., Bühlmann, P. (2010). Stability selection. JRSS Series B 72(4). ‡

[R51] Dawid, A. P. (1984). Statistical theory: The prequential approach. JRSS Series A 147(2). ‡

[R52] Grünwald, P. (2007). The Minimum Description Length Principle. MIT Press. ‡

[R53] Vovk, V., Gammerman, A., Shafer, G. (2005). Algorithmic Learning in a Random World. Springer. ‡

[R54] Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. JMLR 7. ‡

[R55] Gorishniy, Y., Rubachev, I., Khrulkov, V., Babenko, A. (2021). Revisiting deep learning models for tabular data. NeurIPS 2021. ‡

[R56] Holzmüller, D., Grinsztajn, L., Steinwart, I. (2024). Better by default: Strong pre-tuned MLPs and boosted trees on tabular data. NeurIPS 2024. ‡

[R57] Udrescu, S.-M., Tegmark, M. (2020). AI Feynman: A physics-inspired method for symbolic regression. Science Advances 6(16). ‡

[R58] (2026). Learning to Bet for Horizon-Aware Anytime-Valid Testing. ICML 2026; arXiv:2603.19551. <https://arxiv.org/abs/2603.19551>

[R59] Xu, A., Raginsky, M. (2017). Information-theoretic analysis of generalization capability of learning algorithms. NeurIPS 2017. ‡

[R60] Tibshirani, R. J., Barber, R. F., Candès, E. J., Ramdas, A. (2019). Conformal prediction under covariate shift. NeurIPS 2019. ‡

[R61] Caruana, R., Niculescu-Mizil, A., Crew, G., Ksikes, A. (2004). Ensemble selection from libraries of models. ICML 2004. ‡

[R62] Hothorn, T., Bühlmann, P., Kneib, T., Schmid, M., Hofner, B. (2010). Model-based boosting 2.0. JMLR 11. ‡

[R63] Huang, K., Jin, Y., Li, R., Li, M. Y., Candès, E., Leskovec, J. (2025). Automated Hypothesis Validation with Agentic Sequential Falsifications (POPPER). ICML 2025, PMLR 267. <https://proceedings.mlr.press/v267/huang25n.html>

[R64] Valiant, L. G. (1984). A theory of the learnable. Communications of the ACM 27(11). ‡

[R65] Vapnik, V. N. (1998). Statistical Learning Theory. Wiley. ‡

[R66] Bartlett, P. L., Mendelson, S. (2002). Rademacher and Gaussian complexities: Risk bounds and structural results. JMLR 3. ‡

[R67] Zhang, C., Bengio, S., Hardt, M., Recht, B., Vinyals, O. (2017). Understanding deep learning requires rethinking generalization. ICLR 2017. ‡

[R68] Belkin, M., Hsu, D., Ma, S., Mandal, S. (2019). Reconciling modern machine-learning practice and the classical bias–variance trade-off. PNAS 116(32). ‡

[R69] Sun, W., Advani, M., Spruston, N., Saxe, A., Fitzgerald, J. E. (2023). Organizing memories for generalization in complementary learning systems. Nature Neuroscience 26(8), 1438–1448. <https://doi.org/10.1038/s41593-023-01382-9>

[R70] McClelland, J. L., McNaughton, B. L., O'Reilly, R. C. (1995). Why there are complementary learning systems in the hippocampus and neocortex. Psychological Review 102(3), 419–457. ‡

[R71] Kumaran, D., Hassabis, D., McClelland, J. L. (2016). What learning systems do intelligent agents need? Complementary learning systems theory updated. Trends in Cognitive Sciences 20(7). ‡

[R72] Grinsztajn, L., Flöge, K., Key, O., Birkel, F., Jund, P., et al. (2025). TabPFN-2.5: Advancing the State of the Art in Tabular Foundation Models. arXiv:2511.08667. <https://arxiv.org/abs/2511.08667>

[R73] Qu, J., Holzmüller, D., Varoquaux, G., Le Morvan, M. (2026). TabICLv2: A better, faster, scalable, and open tabular foundation model. ICML 2026; arXiv:2602.11139. <https://arxiv.org/abs/2602.11139>

[R74] Tanna, A., Desai, Y., Seth, P., Bouadi, M., Bouarour, N., Sankarapu, V. K. (2026). Ensembling Tabular Foundation Models — A Diversity Ceiling And A Calibration Trap. arXiv:2605.18696. <https://arxiv.org/abs/2605.18696>

[R75] Ye, H.-J., Liu, S.-Y., Chao, W.-L. (2025). A Closer Look at TabPFN v2: Understanding Its Strengths and Extending Its Capabilities. arXiv:2502.17361. <https://arxiv.org/abs/2502.17361>

[R76] Jayawardhana, M., Renbo, Dooley, S., Cherepanova, V., Wilson, A. G., Hutter, F., White, C., Goldstein, T., Goldblum, M. (2025). Transformers Boost the Performance of Decision Trees on Tabular Data across Sample Sizes (PFN-Boost, LLM-Boost). arXiv:2502.02672. <https://arxiv.org/abs/2502.02672>

[R77] Nguyen, D., Jawhar, M., Chesneau, N. (2026). TFM-Retouche: A Lightweight Input-Space Adapter for Tabular Foundation Models. arXiv:2605.06047. <https://arxiv.org/abs/2605.06047>

[R78] Nagler, T., Rügamer, D. (2025). Uncertainty Quantification for Prior-Data Fitted Networks using Martingale Posteriors. arXiv:2505.11325. <https://arxiv.org/abs/2505.11325>

[R79] Ng, K., Fong, E., Frazier, D. T., Knoblauch, J., Wei, S. (2025). TabMGP: Martingale Posterior with TabPFN. arXiv:2510.25154. <https://arxiv.org/abs/2510.25154>

[R80] Wakayama, T., Suzuki, T. (2025). In-Context Learning Is Provably Bayesian Inference: A Generalization Theory for Meta-Learning. arXiv:2510.10981. <https://arxiv.org/abs/2510.10981>

[R81] Bai, Y., Chen, F., Wang, H., Xiong, C., Mei, S. (2023). Transformers as Statisticians: Provable In-Context Learning with In-Context Algorithm Selection. NeurIPS 2023; arXiv:2306.04637. <https://arxiv.org/abs/2306.04637> ‡

[R82] Romera-Paredes, B., et al. (2024). Mathematical discoveries from program search with large language models (FunSearch). Nature 625, 468–475. ‡

[R83] Shojaee, P., et al. (2025). LLM-SR: Scientific Equation Discovery via Programming with Large Language Models. ICLR 2025. ‡

[R84] Hollmann, N., Müller, S., Hutter, F. (2023). Large Language Models for Automated Data Science: Introducing CAAFE for Context-Aware Automated Feature Engineering. NeurIPS 2023. ‡

[R85] Abhyankar, N., Shojaee, P., Reddy, C. K. (2025). LLM-FE: Automated Feature Engineering for Tabular Data with LLMs as Evolutionary Optimizers. arXiv:2503.14434. <https://arxiv.org/abs/2503.14434>

[R86] Thompson, J., Stefanescu, R., Namburi, M. V., Wang, L. (2026). LLM Genetic Feature Engineering. arXiv:2611.31277. <https://arxiv.org/abs/2611.31277>

[R87] Zhang, E., Sagan, N., Tse, D., Zhang, F., Pilanci, M., Blanchet, J. (2026). Learning When to Trust LLM Priors: A Validated Framework for Semantic Prior Integration (Statsformer). arXiv:2601.21410. <https://arxiv.org/abs/2601.21410>

[R88] Matsukawa, T., Shiraishi, T., Nishino, S., Katsuoka, T., Takeuchi, I. (2024). Statistical Test for Auto Feature Engineering by Selective Inference. arXiv:2410.19768. <https://arxiv.org/abs/2410.19768>

[R89] Schneider, L., Bischl, B., Feurer, M. (2025). Overtuning in Hyperparameter Optimization. AutoML 2025, PMLR 293. ‡

[R90] Toledo, E., Hambardzumyan, K., Josifoski, M., Hazra, R., Baldwin, N., et al. (2025). AI Research Agents for Machine Learning: Search, Exploration, and Generalization in MLE-bench. arXiv:2507.02554. <https://arxiv.org/abs/2507.02554>

[R91] Bertran, M. A., Roth, A., Wu, Z. S. (2026). What Fits (Into Few Tokens) Doesn't Overfit: Compression and Generalization in ML Research Agents. arXiv:2606.11045. <https://arxiv.org/abs/2606.11045>

[R92] Lotfi, S., Finzi, M., Kuang, Y., Rudner, T. G. J., Goldblum, M., Wilson, A. G. (2024). Non-Vacuous Generalization Bounds for Large Language Models. ICML 2024. ‡

[R93] Kolesnikov, S. (2023). Wild-Tab: A Benchmark For Out-Of-Distribution Generalization In Tabular Regression. arXiv:2312.01792. <https://arxiv.org/abs/2312.01792>

[R94] Gardner, J., Popovic, Z., Schmidt, L. (2023). Benchmarking Distribution Shift in Tabular Data with TableShift. NeurIPS 2023 (Datasets & Benchmarks); arXiv:2312.07577. <https://arxiv.org/abs/2312.07577> ‡

[R95] Liu, J., Wang, T., Cui, P., Namkoong, H. (2023). On the Need for a Language Describing Distribution Shifts: Illustrations on Tabular Datasets. NeurIPS 2023; arXiv:2307.05284. <https://arxiv.org/abs/2307.05284> ‡

[R96] Bruna, J., Hsu, D. (2025). Survey on Algorithms for multi-index models. arXiv:2504.05426. <https://arxiv.org/abs/2504.05426>

[R97] Varma, V., Shah, R., Kenton, Z., Kramár, J., Kumar, R. (2023). Explaining grokking through circuit efficiency. arXiv:2309.02390. <https://arxiv.org/abs/2309.02390> ‡

[R98] Grau-Moya, J., et al. (2024). Learning Universal Predictors. ICML 2024. ‡

[R99] Xu, Y., Zhao, S., Song, J., Stewart, R., Ermon, S. (2020). A Theory of Usable Information under Computational Constraints (V-information). ICLR 2020. ‡

[R100] van Erven, T., Grünwald, P., de Rooij, S. (2008/2012). Catching Up Faster by Switching Sooner: A Prequential Solution to the AIC-BIC Dilemma. arXiv:0807.1005 (JRSS-B 2012). <https://arxiv.org/abs/0807.1005>

[R101] Stone, C. J. (1985). Additive regression and other nonparametric models. Annals of Statistics 13(2), 689–705. ‡

[R102] Kirkpatrick, J., et al. (2017). Overcoming catastrophic forgetting in neural networks. PNAS 114(13). ‡

[R103] Gorishniy, Y., Rubachev, I., Kartashev, N., Shlenskii, D., Kotelnikov, A., Babenko, A. (2024). TabR: Tabular Deep Learning Meets Nearest Neighbors. ICLR 2024. ‡

[R104] Ye, H.-J., Yin, H.-H., Zhan, D.-C., Chao, W.-L. (2025). Revisiting Nearest Neighbor for Tabular Data: A Deep Tabular Baseline Two Decades Later (ModernNCA). ICLR 2025. ‡

[R106] Mallat, S. (2016). Understanding deep convolutional networks. Phil. Trans. R. Soc. A 374. (khung: bất biến/đối xứng như inductive bias). ‡

[R107] Yang, J., Walters, R., Dehmamy, N., Yu, R. (2023). Generative Adversarial Symmetry Discovery (LieGAN). ICML 2023. ‡

[R108] Rao, R. P. N., Ballard, D. H. (1999). Predictive coding in the visual cortex. Nature Neuroscience 2(1), 79–87. ‡

[R109] Fong, E., Holmes, C., Walker, S. G. (2023). Martingale posterior distributions. Journal of the Royal Statistical Society Series B 85(5). ‡

[R110] Kumaran, D., McClelland, J. L. (2012). Generalization through the recurrent interaction of episodic memories (REMERGE). Psychological Review 119(3). ‡


# 31. Instructions for Coding Agent

1. **Đọc trước:** `README_START_HERE.md` → Mục 14–19 → `EXECUTION_PLAN.yaml` → `EXPERIMENT_REGISTRY.json`.
2. **Bất biến không được vi phạm** (mất tính hợp lệ của Định lý 6):
   - (a) Phép chia S/V trước mọi bước.
   - (b) Không thông số nào của bộ nhớ, đề xuất, ngưỡng hay checkpoint đọc V.
   - (c) Clip $H$, $M$ luôn bật.
   - (d) Assert $Z\ge-1$.
   - (e) Hệ tham chiếu là hệ chỉ-bộ-nhớ dựng trên S.
3. **Thứ tự:**
   - Viết `tests/test_invariants.py` (19.4) và chạy J1.1, J1.2.
   - Theo `EXECUTION_PLAN.yaml`, kích hoạt job khi gate PASS.
   - Song song, viết `TFMMemory` (giao diện 18) để không chặn J2.0.
4. **Thực nghiệm thưa:** chỉ cấu hình trong `config` của job. Mọi ý muốn thêm cấu hình phải thành job mới kèm giả thuyết và được ghi vào registry.
5. **Báo cáo:**
   - Mỗi job ghi `results/<job>/status.json` gồm `{state, gate_result, git_commit, seeds, wall_time, data_hash}` và bảng CSV.
   - Mọi số trong báo cáo phải truy được về một tệp kết quả.
   - Kết quả âm được báo cáo ngang hàng kết quả dương.
6. **Dừng và hỏi lại khi:**
   - G1a FAIL không tìm được lỗi.
   - TFM không thể nhận nhãn phần dư (đổi thiết kế 15.2).
   - Chi phí J2.1 vượt 2× ước tính.
7. **Nhiệm vụ lý thuyết (không cần code):**
   - T-1: viết chặt Mệnh đề 5.
   - T-2: hoàn thiện Mệnh đề 9, bước (1)–(3).
   - T-3: Conjecture 4.

# Phụ lục A. Chi tiết 50 ý tưởng nghiên cứu

### Hướng A — Method-driven

**I02. ECL-v1 làm engine chứng nhận.** *Vấn đề:* Thay đổi cấu trúc được chấp nhận theo training/validation không có bảo đảm. *Động cơ:* Kết quả V1: e-process betting + fixed-sequence giữ FWER trên đường boosting. *Trực giác toán học:* Mỗi bước là giả thuyết H0: R(f+Δ) ≥ R(f) − γ. *Cơ chế:* Giữ nguyên Định lý 1–5; trong V2 là thành phần cổng của EGC. *Khác prior art:* ScoreStop, Amoukou et al. 2026, HCPI/Seldonian (xem V1 §11). *Lợi ích:* Tái dùng lý thuyết đã có. *Thất bại:* Power thấp ở n_V nhỏ. *Khả thi:* Đã cài đặt. *Kiểm chứng:* J1.1, J1.2. *Chi phí:* Thấp. *Tiềm năng:* Trung bình (là nền).

**I03. Sửa xung đột prior của TFM có chứng nhận.** *Vấn đề:* TFM được tiền huấn luyện trên prior tổng hợp; khi dữ liệu thật mâu thuẫn prior (ví dụ xu hướng tuyến tính ngoài miền), TFM sai có hệ thống. *Động cơ:* TFM-Retouche và test-time training cho thấy sửa nhẹ quanh TFM có ích nhưng dựa vào validation thường. *Trực giác toán học:* Thành phần G là chính 'phần sửa prior' — chỉ thêm khi bằng chứng đủ. *Cơ chế:* EGC với F = TFM; thư viện khối gồm LIN và SHAPE trên các cột. *Khác prior art:* TFM-Retouche (sửa trong không gian đầu vào, lùi về khi validation không cải thiện) – không có bảo đảm anytime; PFN-Boost – không có cổng. *Lợi ích:* Bảo đảm không làm tệ TFM. *Thất bại:* TFM đã tốt gần tối ưu; ít chỗ để sửa. *Khả thi:* Trung bình – cần GPU cho n lớn. *Kiểm chứng:* J2.0, J2.1. *Chi phí:* Trung bình. *Tiềm năng:* Cao (thực tiễn).

**I06. UQ bằng martingale posterior cho hệ kép.** *Vấn đề:* EGC chưa cho khoảng tin cậy dự đoán. *Động cơ:* Martingale posterior [R109]; Nagler & Rügamer 2025 [R78]; TabMGP [R79]. *Trực giác toán học:* Bộ nhớ sinh dữ liệu tương lai; G cố định sau chứng nhận. *Cơ chế:* Lấy mẫu dự đoán tuần tự từ F, refit G-replay. *Khác prior art:* Các công trình trên chỉ cho TFM đơn lẻ. *Lợi ích:* UQ phân rã: bất định của cấu trúc vs bộ nhớ. *Thất bại:* Đắt. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D22. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.

**I09. Bộ nhớ kernel trong không gian thứ hạng.** *Vấn đề:* Kernel RBF trên đặc trưng chuẩn hóa nhạy với phân phối lệch và ngoại lai. *Động cơ:* Biến đổi thứ hạng (copula) ổn định, phổ biến trong thống kê phi tham số. *Trực giác toán học:* Khoảng cách trên rank làm bộ nhớ bất biến với biến đổi đơn điệu. *Cơ chế:* Thay _z() bằng rank/(n+1). *Khác prior art:* TabR/ModernNCA [R103, R104] học metric; không dùng như bộ nhớ trong hệ kép. *Lợi ích:* Rẻ. *Thất bại:* Mất thông tin khoảng cách. *Khả thi:* Cao. *Kiểm chứng:* Backlog D16. *Chi phí:* Thấp. *Tiềm năng:* Thấp–trung bình.

**I12. Tổ hợp TFM có chứng nhận.** *Vấn đề:* Tanna et al. 2026: TFM hiện đại rất dư thừa (Q-statistic ≈ 0.96), stacking làm hỏng calibration. *Động cơ:* Chỉ thêm thành viên khi bằng chứng cho thấy cải thiện. *Trực giác toán học:* Thành viên mới = khối; cổng EGC. *Cơ chế:* Thư viện khối = dự đoán OOF của TFM khác. *Khác prior art:* Greedy ensemble selection (Caruana et al. 2004) không có bảo đảm. *Lợi ích:* Tránh bẫy calibration. *Thất bại:* Gain rất nhỏ (trần đa dạng). *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D07. *Chi phí:* Cao (nhiều TFM). *Tiềm năng:* Thấp–trung bình.

**I13. Chọn ngữ cảnh cho TFM như truy hồi có chứng nhận.** *Vấn đề:* TFM giới hạn kích thước ngữ cảnh; n lớn cần chọn ngữ cảnh. *Động cơ:* Ye et al. 2025: chia để trị ở test-time nới giới hạn TFM. *Trực giác toán học:* Ngữ cảnh cục bộ = bộ nhớ cục bộ; G toàn cục. *Cơ chế:* kNN-context cho F; G hợp nhất xu hướng toàn cục. *Khác prior art:* Truy hồi ngữ cảnh cho TFM có sẵn; điểm mới là phân vai toàn cục/cục bộ có cổng. *Lợi ích:* Mở rộng n. *Thất bại:* Chi phí truy hồi. *Khả thi:* Trung bình. *Kiểm chứng:* J2.8, backlog D18. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.

**I20. Feature engineering có chứng nhận.** *Vấn đề:* AFE chọn đặc trưng theo CV → tuyên bố sai. *Động cơ:* Matsukawa et al. 2024 dùng selective inference cho mô hình tuyến tính. *Trực giác toán học:* E-process thay p-value hậu chọn lọc, không cần mô hình tuyến tính. *Cơ chế:* Mỗi đặc trưng sinh ra → khối LIN/SHAPE trên đặc trưng đó. *Khác prior art:* Matsukawa et al. 2024; CAAFE. *Lợi ích:* Áp dụng cho mọi learner. *Thất bại:* Power. *Khả thi:* Cao. *Kiểm chứng:* J2.5. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I32. Chứng nhận dưới dịch chuyển hiệp biến.** *Vấn đề:* Bảo đảm chỉ đúng dưới phân phối P. *Động cơ:* Conformal dưới covariate shift dùng trọng số. *Trực giác toán học:* Betting có trọng số w(x) bị chặn. *Cơ chế:* Z_i ← w(x_i) Z_i / sup w. *Khác prior art:* Tibshirani et al. 2019 (conformal). *Lợi ích:* Mở rộng bảo đảm. *Thất bại:* Trọng số ước lượng. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D17. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I33. Chứng nhận chủ động (active).** *Vấn đề:* Nhãn V đắt. *Động cơ:* Active testing. *Trực giác toán học:* Chọn điểm V có |Δ| lớn để gán nhãn (với trọng số đúng). *Cơ chế:* Lấy mẫu quan trọng. *Khác prior art:* Active testing (Kossen et al.). *Lợi ích:* Ít nhãn hơn. *Thất bại:* Phương sai trọng số. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D20. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I34. Conformal cho hệ kép.** *Vấn đề:* Thiếu khoảng dự đoán. *Động cơ:* Split conformal cần dữ liệu độc lập. *Trực giác toán học:* Dùng V sau chứng nhận (không ảnh hưởng tính hợp lệ của conformal nếu dùng phần V chưa đọc). *Cơ chế:* Phần V còn lại khi e-process dừng sớm. *Khác prior art:* Conformal chuẩn. *Lợi ích:* UQ rẻ. *Thất bại:* Phần V còn lại nhỏ. *Khả thi:* Cao. *Kiểm chứng:* Backlog D22. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I38. EGC phân loại (bộ nhớ trên logit).** *Vấn đề:* V2 prototype chỉ hồi quy. *Động cơ:* Phần lớn TabArena là phân loại. *Trực giác toán học:* Bộ nhớ trên phần dư gradient log-loss. *Cơ chế:* Log-loss bị cắt cho chứng nhận (V1). *Khác prior art:* — *Lợi ích:* Phạm vi. *Thất bại:* Bộ nhớ kernel trên logit kém. *Khả thi:* Cao. *Kiểm chứng:* J2.6. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

### Hướng B — Discovery-driven

**I11. RWK: học kernel nhân chứng (từ V1).** *Vấn đề:* Chọn kernel theo loss overfit ở n nhỏ. *Động cơ:* Kiểm định MMR: hàm nhân chứng ≈ gradient hàm. *Trực giác toán học:* Chọn đặc trưng theo power bác bỏ. *Cơ chế:* Xem V1 I21. *Khác prior art:* RFM/AGOP. *Lợi ích:* Bộ nhớ tốt hơn cho EGC. *Thất bại:* O(n²). *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D21. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.

**I18. Đường cong lesion như công cụ chẩn đoán.** *Vấn đề:* Không biết mô hình dựa vào 'ghi nhớ' hay 'quy luật'. *Động cơ:* Amnesia phân bậc trong thần kinh học. *Trực giác toán học:* Tỉ lệ sai số khi bỏ F = mức phụ thuộc vào bộ nhớ. *Cơ chế:* predict(memory=False). *Khác prior art:* Ablation thông thường; không có diễn giải CLS. *Lợi ích:* Chẩn đoán miễn phí. *Thất bại:* Diễn giải phụ thuộc thư viện khối. *Khả thi:* Cao – đã cài. *Kiểm chứng:* J1.7. *Chi phí:* Rất thấp. *Tiềm năng:* Trung bình.

**I21. So sánh e-process vs selective inference cho AFE.** *Vấn đề:* Chưa rõ phương pháp nào mạnh hơn khi cả hai hợp lệ. *Động cơ:* Cùng mục tiêu kiểm soát phát hiện sai. *Trực giác toán học:* Selective inference dùng toàn dữ liệu; e-process tách V. *Cơ chế:* Mô phỏng mô hình tuyến tính. *Khác prior art:* Matsukawa et al. 2024. *Lợi ích:* Hiểu đánh đổi split vs điều kiện hóa. *Thất bại:* — *Khả thi:* Cao. *Kiểm chứng:* Backlog D28. *Chi phí:* Thấp. *Tiềm năng:* Thấp–trung bình.

**I23. Hợp nhất trễ kiểu grokking.** *Vấn đề:* Varma et al.: grokking xảy ra khi mạch tổng quát hiệu quả hơn mạch ghi nhớ. *Động cơ:* EGC có thể tái hiện hiện tượng: cấu trúc được chứng nhận muộn khi n tăng. *Trực giác toán học:* Điểm chuyển xảy ra khi gain cấu trúc vượt ngưỡng bằng chứng. *Cơ chế:* Theo dõi số bước chứng nhận theo n. *Khác prior art:* Grokking ở mạng nơ-ron. *Lợi ích:* Hiểu chuyển pha ghi nhớ → tổng quát. *Thất bại:* Tương tự chỉ là hình thức. *Khả thi:* Cao. *Kiểm chứng:* J2.3. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I36. Định giá dữ liệu theo bằng chứng hợp nhất.** *Vấn đề:* Điểm nào đóng góp vào quy luật? *Động cơ:* Data valuation. *Trực giác toán học:* Đóng góp của điểm vào log-wealth. *Cơ chế:* Phân rã log e-process theo điểm V. *Khác prior art:* Data Shapley. *Lợi ích:* Rẻ. *Thất bại:* Chỉ cho V. *Khả thi:* Cao. *Kiểm chứng:* Backlog. *Chi phí:* Thấp. *Tiềm năng:* Thấp.

**I43. Ước lượng trần nhiễu để biết khi nào dừng.** *Vấn đề:* Không biết còn bao nhiêu tín hiệu. *Động cơ:* Go-CLS: khả năng dự đoán quyết định mức hợp nhất. *Trực giác toán học:* Phương sai LOO của bộ nhớ ≈ nhiễu + sai số ước lượng. *Cơ chế:* Báo cáo kèm mô hình. *Khác prior art:* Noise ceiling trong thần kinh học. *Lợi ích:* Chẩn đoán. *Thất bại:* Ước lượng thiên lệch. *Khả thi:* Cao. *Kiểm chứng:* J1.3. *Chi phí:* Thấp. *Tiềm năng:* Thấp–trung bình.

**I44. Kiểm toán tuyên bố SOTA bằng e-values.** *Vấn đề:* Benchmark tabular chọn cấu hình nhiều lần trên cùng tập. *Động cơ:* Overtuning (Schneider et al. 2025). *Trực giác toán học:* Tính e-value cho mỗi tuyên bố 'A tốt hơn B'. *Cơ chế:* Công cụ phân tích. *Khác prior art:* Demšar 2006. *Lợi ích:* Cộng đồng. *Thất bại:* Không phải thuật toán. *Khả thi:* Cao. *Kiểm chứng:* Backlog D26. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I50. Hợp nhất toàn phần không cổng như đối chứng khoa học.** *Vấn đề:* Cần chứng minh cổng có tác dụng chứ không chỉ là thêm khối. *Động cơ:* Go-CLS dự đoán hợp nhất toàn phần overfit ở SNR thấp. *Trực giác toán học:* Đường đi không cổng (EGC-path) là đối chứng tự nhiên. *Cơ chế:* predict(path=True). *Khác prior art:* — *Lợi ích:* Kiểm chứng trung tâm. *Thất bại:* — *Khả thi:* Cao – đã cài. *Kiểm chứng:* J1.3, J2.2. *Chi phí:* Rất thấp. *Tiềm năng:* Cao (bằng chứng khoa học).

### Hướng C — First-principles reconstruction

**I08. Cổng phát hiện đối xứng.** *Vấn đề:* Bất biến (đối xứng) là inductive bias mạnh nhưng phải biết trước. *Động cơ:* LieGAN học đối xứng từ dữ liệu; chưa có chứng nhận. *Trực giác toán học:* Khối 'tổng hợp theo nhóm' chỉ được thêm khi bằng chứng cho thấy bất biến cải thiện risk. *Cơ chế:* Ứng viên: hàm của đặc trưng bất biến (tổng, chuẩn, tỉ số). *Khác prior art:* LieGAN (Yang et al. 2023). *Lợi ích:* Ngoại suy theo đối xứng. *Thất bại:* Không gian nhóm quá lớn. *Khả thi:* Thấp–trung bình. *Kiểm chứng:* Backlog D27. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.

**I10. Học biểu diễn theo V-information.** *Vấn đề:* Thông tin Shannon không tính đến giới hạn tính toán của người dùng thông tin. *Động cơ:* V-information (Xu et al. 2020): thông tin 'dùng được' bởi một lớp dự đoán. *Trực giác toán học:* Gain hệ kép chính là V-information mà G thêm vào khi F đã có. *Cơ chế:* Diễn giải lý thuyết cho cổng; ước lượng có điều kiện. *Khác prior art:* V-info dùng cho độ khó dữ liệu (Ethayarajh et al. 2022), chưa dùng làm cổng học. *Lợi ích:* Ngôn ngữ lý thuyết thống nhất. *Thất bại:* Chủ yếu là diễn giải. *Khả thi:* Cao (lý thuyết). *Kiểm chứng:* Mục 16.4. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I15. Switching tiền định (prequential) giữa bộ nhớ và cấu trúc.** *Vấn đề:* Cấu trúc tốt ở n nhỏ, bộ nhớ tốt ở n lớn (hoặc ngược lại) – vấn đề 'catch-up'. *Động cơ:* Switch distribution (van Erven et al.) [R100] giải AIC–BIC dilemma; dự đoán phổ quát kiểu Solomonoff [R98] là giới hạn lý tưởng của trộn mô hình. *Trực giác toán học:* Trọng số giữa F và G theo lịch sử dự đoán tuần tự. *Cơ chế:* Thay cổng cứng bằng mixture có switching; vẫn là e-process. *Khác prior art:* Switch distribution [R100] cho chọn mô hình, chưa cho hệ kép. *Lợi ích:* Mượt hơn cổng nhị phân. *Thất bại:* Mất tính 'cấu trúc tường minh'. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D19. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I19. Hợp đồng ngoại suy: cấu trúc ngoại suy, bộ nhớ nội suy.** *Vấn đề:* Không có nguyên tắc phân vai giữa thành phần nội suy và ngoại suy. *Động cơ:* Các phương pháp OOD tabular không thắng ERM ổn định (Wild-Tab, TableShift). *Trực giác toán học:* Ngoài vùng, chỉ thành phần có bằng chứng cấu trúc nên được tin. *Cơ chế:* Kết hợp I01 + I04. *Khác prior art:* Nghiên cứu OOD tabular tập trung vào huấn luyện bền vững, không vào phân vai. *Lợi ích:* Ngoại suy an toàn hơn. *Thất bại:* Cấu trúc cộng tính không ngoại suy đúng nếu f thật không cộng tính. *Khả thi:* Cao. *Kiểm chứng:* J1.4, J2.4. *Chi phí:* Thấp. *Tiềm năng:* Trung bình–cao.

**I22. Phép chiếu multi-index có chứng nhận.** *Vấn đề:* Hàm phụ thuộc vài hướng ẩn (multi-index) – khó học bằng khối trục tọa độ. *Động cơ:* Khảo sát Bruna & Hsu 2025 về thuật toán multi-index. *Trực giác toán học:* Khối = hàm 1-D của wᵀx với w ước lượng trên S (SIR/gradient). *Cơ chế:* Thêm loại khối PROJ. *Khác prior art:* Projection pursuit regression (cũ); chưa có cổng. *Lợi ích:* Mở rộng thư viện. *Thất bại:* Ước lượng w nhiễu. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D23. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I24. Mã hai phần MDL: chi phí bộ nhớ vs chi phí cấu trúc.** *Vấn đề:* Không có đơn vị chung so sánh ghi nhớ và quy luật. *Động cơ:* MDL (Grünwald 2007); e-value ↔ độ dài mã. *Trực giác toán học:* log e-value = số bit nén thêm nhờ cấu trúc. *Cơ chế:* Diễn giải Định lý 6 bằng độ dài mã. *Khác prior art:* MDL cho chọn mô hình. *Lợi ích:* Lý thuyết. *Thất bại:* — *Khả thi:* Cao. *Kiểm chứng:* Mục 16. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I31. Cổng bất biến nhân quả (đa môi trường).** *Vấn đề:* Quy luật chỉ đúng trong một môi trường không nên được hợp nhất. *Động cơ:* Invariant causal prediction. *Trực giác toán học:* Chứng nhận đồng thời trên nhiều môi trường. *Cơ chế:* Một e-process mỗi môi trường, lấy min. *Khác prior art:* ICP (Peters et al.). *Lợi ích:* Ngoại suy theo môi trường. *Thất bại:* Cần nhãn môi trường; power giảm. *Khả thi:* Trung bình. *Kiểm chứng:* J2.4 (một phần), backlog D17. *Chi phí:* Thấp. *Tiềm năng:* Trung bình–cao.

**I45. Cận PAC-Bayes nén cho cấu trúc đã hợp nhất.** *Vấn đề:* Không có cận tổng quát hóa cho G. *Động cơ:* Lotfi et al. 2024: cận nén không rỗng cho LLM. *Trực giác toán học:* G nhỏ (vài chục khối) → độ dài mô tả ngắn → cận chặt. *Cơ chế:* Tính cận nén song song với chứng nhận. *Khác prior art:* PAC-Bayes nén. *Lợi ích:* Bảo đảm bổ sung không cần V. *Thất bại:* Cận lỏng. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D29. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I48. Đường cong học đơn điệu nhờ hợp nhất có cổng.** *Vấn đề:* Learner không đơn điệu theo n. *Động cơ:* Bousquet et al. 2022; Viering et al. 2020. *Trực giác toán học:* Mỗi lần cập nhật được chứng nhận → đơn điệu với xác suất cao. *Cơ chế:* Kế thừa Hệ quả 1 (V1). *Khác prior art:* Monotone learning. *Lợi ích:* Lý thuyết. *Thất bại:* Bảo đảm chỉ với xác suất ≥ 1−α. *Khả thi:* Cao. *Kiểm chứng:* J2.3. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

### Hướng D — Cross-disciplinary

**I04. Cổng mới lạ của bộ nhớ (hippocampal novelty).** *Vấn đề:* Bộ nhớ kernel/kNN vẫn đóng góp mạnh khi truy vấn nằm ngoài vùng dữ liệu, gây sai số ngoại suy. *Động cơ:* Hồi hải mã phát hiện mới lạ; với kích thích mới, hệ thống dựa vào tri thức tổng quát hơn là ký ức cụ thể. *Trực giác toán học:* Hệ số quen thuộc s(x) = min(1, mean_j k(x,x_j)/q05) đo mật độ ngữ cảnh; bộ nhớ nhân với s(x). *Cơ chế:* KernelMemory.weights(): W ← s(x)·W; q05 tính chỉ từ ngữ cảnh (không nhìn V). *Khác prior art:* Phát hiện OOD theo mật độ là cũ; điểm mới là dùng nó để điều phối giữa bộ nhớ và cấu trúc đã chứng nhận. *Lợi ích:* Smoke: giảm RMSE ngoại suy 1.135 → 1.058 và trong vùng 0.647 → 0.609 (n=2000, 3 seed). *Thất bại:* Khi d lớn, mật độ kernel kém thông tin. *Khả thi:* Cao – đã cài đặt. *Kiểm chứng:* J1.4, J2.2. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I16. Hợp nhất qua replay (giấc ngủ).** *Vấn đề:* G chỉ học từ dữ liệu thật; ở n nhỏ thiếu mẫu. *Động cơ:* Trong CLS, hồi hải mã 'phát lại' ký ức để huấn luyện vỏ não; REMERGE. *Trực giác toán học:* Sinh mẫu giả từ F (đã khử nhiễu) để fit khối G. *Cơ chế:* Fit khối trên (X_replay, F(X_replay)); chứng nhận vẫn trên V thật. *Khác prior art:* Generative replay trong continual learning; không có cổng. *Lợi ích:* Khối mượt hơn. *Thất bại:* Khuếch đại thiên lệch của F. *Khả thi:* Cao. *Kiểm chứng:* Backlog D20. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I17. Hợp nhất từng phần tối ưu theo khả năng dự đoán.** *Vấn đề:* Go-CLS chỉ ra mức hợp nhất tối ưu phụ thuộc SNR. *Động cơ:* Cổng nhị phân chỉ xấp xỉ quy tắc tối ưu liên tục. *Trực giác toán học:* η của bước hợp nhất = hệ số co (shrinkage) tối ưu ước lượng từ OOF. *Cơ chế:* Line search η trên S đã đóng vai trò này; kiểm tra định lượng. *Khác prior art:* Go-CLS (tuyến tính, phân tích). *Lợi ích:* Nối thẳng với lý thuyết thần kinh. *Thất bại:* Không khớp ngoài mô hình tuyến tính. *Khả thi:* Cao. *Kiểm chứng:* J3.6. *Chi phí:* Thấp. *Tiềm năng:* Trung bình–cao (khoa học).

**I25. Phân tầng phần dư kiểu predictive coding.** *Vấn đề:* Học phần dư nhiều tầng không có tiêu chí dừng. *Động cơ:* Predictive coding (Rao & Ballard 1999) [R108]: mỗi tầng dự đoán lỗi của tầng dưới. *Trực giác toán học:* F là tầng lỗi; G là tầng dự đoán. *Cơ chế:* EGC là trường hợp hai tầng; mở rộng nhiều tầng. *Khác prior art:* Mạng predictive coding. *Lợi ích:* Kiến trúc tổng quát. *Thất bại:* Phức tạp. *Khả thi:* Thấp. *Kiểm chứng:* Backlog D30. *Chi phí:* Trung bình. *Tiềm năng:* Thấp–trung bình.

**I26. Thô hóa kiểu nhóm tái chuẩn hóa (RG).** *Vấn đề:* Đặc trưng chiều cao chứa cấu trúc đa thang. *Động cơ:* RG trong vật lý thống kê. *Trực giác toán học:* Khối = trung bình nhóm đặc trưng tương quan. *Cơ chế:* Thêm khối COARSE. *Khác prior art:* Liên hệ RG–deep learning là diễn giải. *Lợi ích:* Giảm chiều có diễn giải. *Thất bại:* Tabular hiếm khi có thang tự nhiên. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D31. *Chi phí:* Thấp. *Tiềm năng:* Thấp.

**I27. Hiệu ứng Baldwin: đồng hóa di truyền của hành vi học được.** *Vấn đề:* Khi nào một hành vi học được (linh hoạt) trở thành bẩm sinh (cứng)? *Động cơ:* Sinh học tiến hóa: hành vi học được lặp lại ổn định có thể bị đồng hóa. *Trực giác toán học:* Đúng cấu trúc của EGC: bộ nhớ = học trong đời, G = bẩm sinh, cổng = áp lực chọn lọc. *Cơ chế:* Diễn giải; gợi ý ngưỡng γ > 0 như chi phí của tính cứng. *Khác prior art:* Mô phỏng Hinton–Nowlan (1987). *Lợi ích:* Trực giác cho γ. *Thất bại:* Chỉ là ẩn dụ. *Khả thi:* Cao. *Kiểm chứng:* Mục 7. *Chi phí:* Thấp. *Tiềm năng:* Thấp.

**I28. Thị trường giả thuyết theo của cải (betting).** *Vấn đề:* Nhiều bộ đề xuất (cây, LLM, ký hiệu) cạnh tranh ngân sách bằng chứng. *Động cơ:* Kinh tế học: phân bổ vốn theo hiệu quả quá khứ; e-process là của cải. *Trực giác toán học:* Ngân sách V phân theo log-wealth của mỗi bộ đề xuất. *Cơ chế:* Mixture e-process theo bộ đề xuất. *Khác prior art:* Online multiple testing với e-values (Xu & Ramdas 2024). *Lợi ích:* Tự động phân bổ. *Thất bại:* Phức tạp. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D32. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I29. Cải tiến chính sách an toàn (control).** *Vấn đề:* Cập nhật bộ điều khiển có thể làm tệ hơn. *Động cơ:* HCPI/Seldonian. *Trực giác toán học:* G là chính sách mặc định; F là điều chỉnh cục bộ. *Cơ chế:* Chuyển EGC sang RL offline. *Khác prior art:* HCPI. *Lợi ích:* Mở rộng phạm vi. *Thất bại:* Ngoài phạm vi tabular. *Khả thi:* Thấp. *Kiểm chứng:* Ngoài phạm vi V2. *Chi phí:* Cao. *Tiềm năng:* Trung bình.

**I30. Chọn lọc dòng vô tính + dung nạp (miễn dịch).** *Vấn đề:* Khối nhiễu được chọn nhầm. *Động cơ:* Hệ miễn dịch loại bỏ tế bào phản ứng với 'bản thân' (negative selection). *Trực giác toán học:* Khối phản ứng với dữ liệu hoán vị = khối nhiễu → loại trước khi xếp hạng. *Cơ chế:* Sàng lọc bằng dữ liệu hoán vị trên S. *Khác prior art:* Permutation importance, knockoffs. *Lợi ích:* Giảm ứng viên giả. *Thất bại:* Tốn gấp đôi. *Khả thi:* Cao. *Kiểm chứng:* Backlog D24. *Chi phí:* Thấp. *Tiềm năng:* Thấp.

**I37. Quên có chọn lọc: nén bộ nhớ sau hợp nhất.** *Vấn đề:* Bộ nhớ tăng tuyến tính theo n. *Động cơ:* Sau hợp nhất, ký ức hồi hải mã suy giảm. *Trực giác toán học:* Điểm có phần dư nhỏ sau G có thể bỏ khỏi ngữ cảnh. *Cơ chế:* Lọc ngữ cảnh theo |y − G|. *Khác prior art:* Coreset. *Lợi ích:* Giảm chi phí. *Thất bại:* Bỏ nhầm điểm hiếm. *Khả thi:* Cao. *Kiểm chứng:* Backlog D18. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I39. Bộ nhớ Hopfield/fast-weights.** *Vấn đề:* Bộ nhớ kernel không học được. *Động cơ:* Mạng Hopfield hiện đại ≈ attention ≈ kernel smoother. *Trực giác toán học:* Thay kernel cố định bằng attention học được. *Cơ chế:* F = attention trên ngữ cảnh. *Khác prior art:* TabR (Gorishniy et al. 2024) [R103]. *Lợi ích:* Bộ nhớ mạnh hơn. *Thất bại:* Cần huấn luyện → rò rỉ S. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.

**I41. Hợp nhất đa thang thời gian.** *Vấn đề:* Hai hệ có thể không đủ. *Động cơ:* Synaptic tagging; nhiều tầng hợp nhất. *Trực giác toán học:* Cổng α khác nhau cho từng tầng. *Cơ chế:* Chuỗi EGC. *Khác prior art:* — *Lợi ích:* Tổng quát hóa. *Thất bại:* Phức tạp. *Khả thi:* Thấp. *Kiểm chứng:* Backlog. *Chi phí:* Trung bình. *Tiềm năng:* Thấp.

**I49. Khối ràng buộc thứ nguyên (vật lý).** *Vấn đề:* Dữ liệu khoa học có đơn vị. *Động cơ:* Phân tích thứ nguyên; AI Feynman. *Trực giác toán học:* Chỉ đề xuất khối đồng nhất về thứ nguyên. *Cơ chế:* Lọc thư viện theo đơn vị cột. *Khác prior art:* AI Feynman. *Lợi ích:* Khám phá phương trình. *Thất bại:* Cần metadata đơn vị. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D24. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

### Hướng E — Hybrid adaptive

**I01. EGC – Evidence-Gated Consolidation (thuật toán được chọn).** *Vấn đề:* Học máy dạng bảng hiện đại tách thành hai cực: bộ nhớ phi tham số/in-context (TFM, kNN, kernel) dự đoán mạnh trong vùng dữ liệu nhưng không có cấu trúc tường minh và ngoại suy kém; mô hình cấu trúc (cộng tính, ký hiệu) ngoại suy và giải thích được nhưng dễ sai khi cấu trúc giả. Chưa có cơ chế nguyên tắc quyết định khi nào một quy luật được 'chuyển' từ bộ nhớ sang cấu trúc. *Động cơ:* Lý thuyết Go-CLS (Sun et al. 2023): chỉ những ký ức dự đoán được mới nên được hợp nhất vào vỏ não; hợp nhất mọi thứ làm overfit nhiễu. Học máy có thể dùng kiểm định anytime-valid làm 'tín hiệu khả năng dự đoán' thay cho cổng do não học. *Trực giác toán học:* Dự đoán hệ kép u = G + W(y−G). Hợp nhất khối h thay đổi dự đoán Δ = h − W h(X_ctx): chỉ phần của h mà bộ nhớ CHƯA biểu diễn được mới có giá trị. E-process trên V đo chính phần đó và kiểm soát sai lầm loại I của mọi quyết định hợp nhất. *Cơ chế:* Bộ nhớ F (kernel ridge hoặc TFM) trên phần dư của G; engine đề xuất cross-fitting trung thực trên S xếp hạng khối theo SNR của gain hệ kép (pha trộn gain của G đứng riêng, β); engine chứng nhận ECL trên V so với hệ chỉ-bộ-nhớ; cổng mới lạ làm mờ bộ nhớ ngoài vùng quen thuộc. *Khác prior art:* PFN-Boost/LLM-Boost cộng TFM và cây không có chứng nhận và không dùng 'phần bộ nhớ chưa biểu diễn'; TFM-Retouche sửa đầu vào TFM và lùi về TFM gốc theo validation; Go-CLS là mô hình khoa học thần kinh tuyến tính, không phải thuật toán học máy; ECL-v1 chứng nhận so với hằng số, không có bộ nhớ. *Lợi ích:* Bảo đảm không tệ hơn hệ chỉ-bộ-nhớ (xác suất ≥ 1−α); tự động tắt hợp nhất khi dữ liệu nhiễu; lõi G giải thích được và ngoại suy tốt hơn bộ nhớ. *Thất bại:* Khi bộ nhớ yếu (n nhỏ, d lớn), mốc so sánh yếu nên bảo đảm ít giá trị; chi phí O(n²) của bộ nhớ kernel; thư viện khối thiếu. *Khả thi:* Cao – prototype chạy trên CPU (≈ 3–10 s ở n ≤ 2000). *Kiểm chứng:* J1.2–J1.7, J2.1–J2.4, J3.2, J3.6. *Chi phí:* Thấp (kernel) đến trung bình (TFM, GPU). *Tiềm năng:* Cao: một nguyên lý chung 'bộ nhớ + cấu trúc + bằng chứng' nối học in-context với học cấu trúc.

**I05. Học chương trình do LLM đề xuất qua cổng chứng nhận.** *Vấn đề:* LLM sinh đặc trưng/chương trình (CAAFE, LLM-FE, FunSearch) chọn theo điểm validation lặp đi lặp lại → overfit vào validation. *Động cơ:* Bertran–Roth–Wu 2026: độ dài mô tả của quá trình tìm kiếm giải thích vì sao overfit ít xảy ra; e-process cho bảo đảm trực tiếp hơn. *Trực giác toán học:* Mỗi chương trình là một khối; cổng EGC đo phần chưa được bộ nhớ biểu diễn. *Cơ chế:* LLM chỉ thấy S (và tên cột); khối được thêm vào thư viện; chứng nhận như mọi khối. *Khác prior art:* CAAFE giữ thay đổi khi CV tốt hơn; Statsformer dùng OOF để trọng số hóa prior LLM; kiểm định selective-inference cho AFE (Matsukawa et al. 2024) cho mô hình tuyến tính. *Lợi ích:* Đưa tri thức ngữ nghĩa vào an toàn. *Thất bại:* LLM có thể đã 'thấy' bộ dữ liệu công khai (rò rỉ kiến thức). *Khả thi:* Trung bình (API). *Kiểm chứng:* J2.5. *Chi phí:* Trung bình. *Tiềm năng:* Cao nếu J2.5 thành công.

**I07. Học liên tục có cổng bằng chứng.** *Vấn đề:* Catastrophic forgetting; mô hình cũ bị ghi đè. *Động cơ:* CLS ra đời để giải thích tránh can nhiễu; hợp nhất chậm và có chọn lọc. *Trực giác toán học:* G chỉ đổi khi được chứng nhận trên dữ liệu mới VÀ không hại nhiệm vụ cũ (kiểm định đồng thời). *Cơ chế:* Hai e-process (mới/cũ) kết hợp bằng min hoặc Bonferroni. *Khác prior art:* EWC (Kirkpatrick et al. 2017) [R102] dùng phạt tham số, không có bảo đảm thống kê. *Lợi ích:* Không quên có bảo đảm. *Thất bại:* Cần giữ mẫu nhiệm vụ cũ. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D25. *Chi phí:* Trung bình. *Tiềm năng:* Cao.

**I14. Ngân sách độ dài mô tả cho tìm kiếm của agent.** *Vấn đề:* Agent nghiên cứu ML lặp hàng trăm thử nghiệm trên cùng validation. *Động cơ:* Bertran–Roth–Wu 2026 nối overfit với số bit thông tin rút từ validation. *Trực giác toán học:* E-process đếm 'bit bằng chứng' đã tiêu; độ dài mô tả đếm 'bit tìm kiếm'. *Cơ chế:* Giao thức reuse của ECL (mức α/(A·L^a)) như ngân sách mô tả. *Khác prior art:* Ladder (Blum & Hardt 2015), reusable holdout. *Lợi ích:* Cầu nối với tự động hóa nghiên cứu. *Thất bại:* Bảo đảm bảo thủ. *Khả thi:* Cao (lý thuyết + mô phỏng). *Kiểm chứng:* Backlog D29. *Chi phí:* Thấp. *Tiềm năng:* Trung bình–cao.

**I35. Chưng cất TFM thành cấu trúc có chứng nhận.** *Vấn đề:* TFM là hộp đen. *Động cơ:* Lõi G của EGC-TFM là phần giải thích được của dự đoán. *Trực giác toán học:* Tỉ lệ phương sai dự đoán do G giải thích = độ 'giải thích được'. *Cơ chế:* Báo cáo G + lesion. *Khác prior art:* Surrogate/distillation không có bảo đảm. *Lợi ích:* Giải thích có kiểm soát sai. *Thất bại:* G nhỏ khi TFM đã tốt. *Khả thi:* Cao. *Kiểm chứng:* J2.7. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I40. Hợp nhất metric: G định hình kernel của F.** *Vấn đề:* Kernel isotropic bỏ qua cấu trúc đã học. *Động cơ:* RFM/AGOP: gradient của dự đoán định hình metric. *Trực giác toán học:* Sau hợp nhất, dùng gradient của G làm metric cho bộ nhớ. *Cơ chế:* Mahalanobis với ma trận từ G. *Khác prior art:* RFM (Radhakrishnan et al.). *Lợi ích:* Bộ nhớ thích nghi. *Thất bại:* Vòng phản hồi có thể khuếch đại sai. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D21. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I42. Giải hợp nhất khi bằng chứng đảo chiều (drift).** *Vấn đề:* Quy luật cũ sai khi thế giới đổi. *Động cơ:* E-process tiếp tục chạy trên dữ liệu mới. *Trực giác toán học:* Kiểm định H0 ngược: khối không còn hữu ích. *Cơ chế:* E-process giám sát; loại khối khi bị bác bỏ. *Khác prior art:* Drift detection. *Lợi ích:* Thích nghi. *Thất bại:* Power. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog D25. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I46. Bộ nhớ như máy dò tương tác.** *Vấn đề:* Tìm tương tác bậc cao tốn kém. *Động cơ:* Phần dư bộ nhớ chứa tín hiệu chưa hợp nhất. *Trực giác toán học:* Đo gradient của F để gợi ý cặp đặc trưng cho khối PAIR. *Cơ chế:* Thay chọn cặp theo SHAPE bằng theo F. *Khác prior art:* — *Lợi ích:* Thư viện PAIR tốt hơn. *Thất bại:* F nhiễu. *Khả thi:* Cao. *Kiểm chứng:* Backlog D23. *Chi phí:* Thấp. *Tiềm năng:* Trung bình.

**I47. Dữ liệu rất nhỏ: TFM + prior LLM qua cổng.** *Vấn đề:* n < 300: không đủ V. *Động cơ:* Statsformer kết hợp prior LLM với OOF. *Trực giác toán học:* Prior LLM làm khối; TFM làm bộ nhớ; cổng với α lớn hơn hoặc giao thức fresh. *Cơ chế:* Giao thức reuse. *Khác prior art:* Statsformer. *Lợi ích:* Mở rộng xuống n nhỏ. *Thất bại:* Power gần 0. *Khả thi:* Trung bình. *Kiểm chứng:* Backlog. *Chi phí:* Trung bình. *Tiềm năng:* Trung bình.


# Phụ lục B. Kết quả kiểm tra sơ bộ của prototype [SƠ BỘ]

*Nguồn:* `code/experiments/egc_selective.py` → `results/egc_selective_results.json`; `egc_stepcap.py` → `results/egc_stepcap.json`; kiểm thử `tests/test_egc.py` (3 PASS) và `tests/test_evalue.py` (V1).

- **Thiết kế (thưa):** E1 = SYN-MIX, n ∈ {500, 2000}, σ=1; E2 = n=1000, σ ∈ {0.5, 4}; E3 = null, n=500, 30 seed.
- **Seed:** 3 cho E1–E2.
- **Đơn vị bảng:** RMSE so với f, dạng trung bình ± độ lệch chuẩn qua seed.
- **Ký hiệu cột:** "in" = trong vùng; "ex" = ngoại suy ($x_0\in[1,1.5]$).
- **Baseline:** fit trên toàn bộ dữ liệu huấn luyện. EGC(S) và path chỉ fit trên S.

**E1: SYN-MIX, σ=1.**

| Phương pháp | n=500 in | n=500 ex | n=2000 in | n=2000 ex |
|:------------------------------|:--------:|:--------:|:--------:|:--------:|
| Memory-only (kernel, novelty) | 1.408±.018 | 1.584±.087 | 1.164±.006 | 1.407±.028 |
| HGB (mặc định) | **0.870±.007** | 1.443±.054 | 0.635±.007 | 1.212±.076 |
| ECL-v1 (additive, refit) | 0.967±.063 | **1.017±.064** | 0.640±.041 | **0.933±.215** |
| EGC-path (không cổng, S) | 1.258±.133 | 1.398±.316 | 0.731±.010 | 1.105±.021 |
| EGC (S, có chứng nhận) | 1.400±.216 | 1.571±.311 | 0.725±.012 | 1.178±.062 |
| EGC-refit | 1.240±.227 | 1.463±.234 | **0.609±.006** | 1.058±.069 |
| EGC-lesion (chỉ G) | 1.771±.595 | 2.413±.886 | 0.634±.010 | 1.124±.034 |
| EGC-refit, không cổng mới lạ | — | — | 0.647±.038 | 1.135±.101 |
| Số bước được chứng nhận (3 seed) | 0, 8, 0 |  | 16, 16, 32 |  |
| Thời gian fit EGC (2 lõi CPU) | 3.1 s |  | 10.4 s |  |

**E2: SYN-MIX, n=1000.**

| Phương pháp | σ=0.5 in | σ=0.5 ex | σ=4 in | σ=4 ex |
|:------------------------------|:--------:|:--------:|:--------:|:--------:|
| Memory-only (kernel, novelty) | 1.209±.010 | 1.431±.038 | **1.660±.019** | **1.897±.050** |
| HGB (mặc định) | 0.653±.036 | 1.259±.043 | 1.770±.049 | 2.107±.143 |
| ECL-v1 (additive, refit) | **0.618±.055** | **0.825±.248** | 2.023±.234 | 2.692±.516 |
| EGC-path (không cổng, S) | 0.818±.115 | 1.133±.090 | 1.949±.167 | 2.139±.191 |
| EGC (S, có chứng nhận) | 0.807±.124 | 1.136±.043 | 1.750±.028 | 2.015±.098 |
| EGC-refit | 0.719±.107 | 1.008±.101 | **1.660±.019** | **1.897±.050** |
| EGC-lesion (chỉ G) | 0.866±.271 | 1.119±.181 | 2.185±.009 | 3.037±.027 |
| Số bước được chứng nhận (3 seed) | 16, 32, 16 |  | 0, 0, 0 |  |
| Thời gian fit EGC (2 lõi CPU) | 5.4 s |  | 4.5 s |  |

**Null (E3):** 0/30 lần có bước được chứng nhận. Đường không cổng có trung vị 14.5 bước, tức là không có cổng thì đề xuất *luôn* thêm cấu trúc giả.

**Theo dõi một yếu tố (H24):** σ=0.5 với max_steps=64 cho in 0.719±.107 / ex 1.008±.101, giống hệt max_steps=32. Đường dài tới 49–64 bước, nhưng checkpoint được chứng nhận vẫn là 16/32/16.

**Đọc kết quả một cách trung thực.**

- (1) Cổng hoạt động như dự kiến về *định tính*: tắt ở σ=4, mở ở σ thấp, không chứng nhận sai dưới null.
- (2) EGC tốt nhất trong vùng chỉ ở một cấu hình (n=2000, σ=1).
- (3) EGC kém HGB ở n=500 và kém ECL-v1 ở σ=0.5 và khi ngoại suy. Nguyên nhân chính là bộ nhớ kernel: yếu ở n nhỏ, và hấp thụ tín hiệu tuyến tính mà G lẽ ra học.
- (4) Các con số này *không* đủ để tuyên bố về hiệu năng thực tế. Chúng quyết định ưu tiên của kế hoạch: TFM làm bộ nhớ (J2.0), β và cổng mới lạ (J1.4, J1.6), H24 (J2.2).
