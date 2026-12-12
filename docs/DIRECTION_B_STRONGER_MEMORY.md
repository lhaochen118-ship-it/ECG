# Hướng (b) — Bộ nhớ mạnh hơn cho EGC (đề xuất, CHƯA khoá giao thức)

Trạng thái: đề xuất sau D-014/J3.4/J3.7 (2026-12-12). Chưa chạy gì của hướng này. Trước mọi lần chạy thật: chủ dự án
duyệt, ghi D-0xx, khoá giao thức bằng commit (luật bất biến của `CLAUDE.md`). Tài liệu chuyển giao chung: `docs/HANDOFF.md`.

## 1. Vì sao hướng này (bằng chứng, không phải cảm nhận)

| Bằng chứng | Nguồn | Ý nghĩa cho hướng (b) |
|---|---|---|
| 26/26 thất bại của nhánh kernel quy về **MEM-KERNEL**: phần hợp nhất không bao giờ làm tệ hơn memory (consolidation ≤ 0.01, thường âm tới −0.16), toàn bộ khoảng cách tới TFM là của kernel memory (2–113 %) | J3.4 `results/J3.4/failures.md` | Nút thắt là chất lượng F, không phải cổng/chứng nhận |
| EGC (kernel) ≥ memory của chính nó: J1.5 6/6; thăm dò 30 bộ TabArena: kém 0/30 (1/30 theo luật là nhiễu 3.7e-15), tốt hơn 12/30; phân loại 22 bộ: kém 0/22, tốt hơn 10/22 | J1.5, J2.6, J3.4 | Cơ chế G hoạt động và an toàn trên memory yếu |
| Với memory = TFM (TabICL v2): phần dư gần như **không học được** (MEMORY-OPTIMAL 16/17 ca tfm), 0 bước chứng nhận ở J2.0 (mọi ô), J2.1c 121/123 unit 0 bước, J2.8 SYN-MIX 0 bước mọi n (EGC-TFM = TFM RMSE 0.451/0.231/0.164, trong khi kernel EGC 0.788/0.449/0.365 chỉ ngang HGB 0.723/0.463/0.341) | J2.0, J3.4, J2.1c, J2.8 | Giả thuyết (chưa kiểm — chính là HB2): memory càng mạnh, chỗ cho G càng ít — **căng thẳng trung tâm** của hướng này; có phản ví dụ (memory gap / gain_low: airfoil 1.056/0.078, Fiat 0.161/0.006, miami 0.265/≈0) |
| Ở d = 20 (cấu trúc cộng tính thấp chiều) memory kernel gần như không học (RMSE 0.57→0.52 khi n 500→4000, độ dốc −0.04) còn EGC học tốt (0.31→0.16, độ dốc −0.32) | J3.5 | Gợi ý (chưa chứng minh): giá trị của G có thể lớn nhất khi memory yếu trước cấu trúc thấp chiều — nhưng J3.5 không có nhánh ECL-v1, J2.3 cho thấy ECL-v1 không memory dốc như vậy, CI chồng nhau; memory mạnh có thể "ăn" mất phần này |
| EGC-TFM tốn 8.3–43.5× TFM (telescoping, nhiều lần gọi in-context); kernel chính xác O(n²–n³): n = 20 000 → 1 517 s/19 GB, n = 50 000 → 3 310 s/119 GB | J2.0, J2.8, J2.8x | Memory mới phải vừa mạnh vừa **tuyến tính theo nhãn** (W rẻ) vừa mở rộng được |
| Bộ phân loại: memory = TFM hồi quy trên phần dư Newton kém bộ phân loại TabICL gốc (clf_mem_gap tới 1.42, hazelnut); memory = logit TabICL cố định ⇒ ≈ TFM, 0 bước | J3.4 (MEM-LOGIT 14/17), J2.1c | Phân loại cần memory riêng, không phải TFM-hồi quy-trên-w |
| Kernel hiện tại rất thô: RBF đẳng hướng trên z-score, γ median heuristic, λ LOO, cột định danh mã hoá thứ tự (D-011) | `ecl/egc.py::KernelMemory`, ALGORITHM_SPECIFICATION §15.2 | Có nhiều cải tiến rẻ chưa thử (ARD, kernel định danh, rank) |

## 2. Câu hỏi nghiên cứu

**Q-B (chính):** Có tồn tại bộ nhớ F (i) tiến gần độ chính xác TFM, (ii) vẫn là *smoother tuyến tính theo nhãn*
(Δ = h − W h tính chính xác ⇒ chứng nhận, refit, lesion, novelty giữ nguyên lý thuyết, chi phí ≤ 10× TFM), (iii) còn để
lại cấu trúc thấp chiều cho G — để EGC(F) không tệ hơn TFM và tốt hơn trên ≥ 20 % bộ?

**Q-B′ (dự phòng, nếu Q-B âm):** Nếu memory mạnh hấp thụ hết cấu trúc, giá trị còn lại của EGC nằm ở đâu: ngoại suy
(J1.4/J2.4), d lớn–n nhỏ (J3.5), giải thích (tỉ lệ phương sai do G, J2.7), chi phí?

Dự đoán trung thực trước khi chạy: memory càng gần TFM thì số bước chứng nhận càng giảm (đã thấy với TFM). Kết quả có
khả năng nhất là một **đường biên** độ chính xác ↔ "chỗ cho G"; hướng này đo đường biên đó thay vì giả định thắng.

## 3. Ứng viên bộ nhớ (đều phải có `weights(Xq)` hoặc W rẻ; chỉ dùng S — I1/I2)

| ID | Bộ nhớ | Ý tưởng gốc | Tuyến tính? | Chi phí | Rủi ro |
|---|---|---|---|---|---|
| M0 | Kernel hiện tại (đối chứng) | §15.2 | có | O(n³) | — |
| M1 | **Kernel ARD**: độ dài thang theo từng cột, chọn trên S bằng LOO/GCV dạng đóng (gradient) hoặc marginal likelihood GP | — | có | O(n³)×bước tối ưu | overfit thang ở n nhỏ |
| M2 | **Kernel kiểu dữ liệu**: rank/copula cho số (I09/D16) × kernel Hamming/one-hot cho cột định danh (thay mã thứ tự D-011) | I09, D16 | có | như M0 | mất thông tin khoảng cách |
| M3 | **RFM/AGOP**: lặp kernel ridge → ma trận gradient trung bình M → kernel Mahalanobis (I11, I40, D21) | I11, I40, D21 | có (bước cuối) | 3–5 × M0 | vòng phản hồi; metric học trên S dùng trong cross-fit → thiên vị kiểu naive-OOF (J2.2: naive_oof +47 % ngoại suy) ⇒ học metric theo fold |
| M4 | **Kernel trên embedding TFM không nhãn**: φ(x) = biểu diễn hàng của TabICL *trước* khối ICL có nhãn (column embedding + row interaction không dùng y) → kernel ridge / kNN trên φ | I13, I39 (bản không huấn luyện) | có | 1 lần forward + O(n³) hoặc kNN | φ có thể vẫn ngầm cần nhãn để tốt; kiểm I2: φ không đọc y nên được tính trên S∪V∪test |
| M5 | **TFM tuyến tính hoá**: W = ∂ŷ/∂y_ctx (Jacobian theo nhãn ngữ cảnh, autograd), Δ ≈ h − W h | mới | xấp xỉ | 1 backward/khối | sai số tuyến tính hoá; phải đo so với telescoping chính xác (D-007) |
| M6 | **Mở rộng**: Nyström / RFF (m = 2–4k điểm cảm ứng) hoặc kNN thưa trên M1–M4 | I13, I37, D18 | có | O(n m²) | mất độ chính xác cục bộ |
| M7 | **Tổ hợp smoother**: F = Σ a_i W_i (a ≥ 0 chọn trên S bằng LOO), ví dụ M1 + M4-kNN | I12 | có | tổng | chọn a rò rỉ nhẹ trong S (chỉ ảnh hưởng đề xuất) |
| C1 | **Phân loại**: kernel ridge trên phần dư Newton dùng φ của M4 (thay RBF trên x) | I38 | có | như M4 | — |
| C2 | Phân loại: logit TabICL cố định + G (EGC-TFMc, đã chạy J2.1c) | D-016 | offset | ≈ TFM | đã thấy 0 bước → chỉ làm đối chứng |

Không dùng: memory cần huấn luyện có giám sát trên S (TabR/attention học, I39 bản gốc) — phải tách thêm dữ liệu (§15.9
ALGORITHM_SPECIFICATION); để sau nếu M1–M5 âm.

## 4. Giả thuyết (tiêu chí đặt trước; ngưỡng cuối cùng chốt khi khoá giao thức)

| ID | Giả thuyết | Ủng hộ nếu | Bác bỏ nếu | Job |
|---|---|---|---|---|
| HB1 | Có memory tuyến tính trong M1–M7 có khoảng cách trung vị tới TFM ≤ 5 % trên 20 bộ dev | trung vị rel gap ≤ 0.05 với ≥ 1 ứng viên, chi phí ≤ 10× TFM | mọi ứng viên > 0.15 | JB0 |
| HB2 | Memory mạnh hơn → ít chỗ cho G (đường biên) | tương quan âm có ý nghĩa giữa độ chính xác memory và gain_low/gain_full của phần dư (thước đo J3.4) qua (bộ × memory) | không tương quan | JB0 |
| HB3 | H04 giữ với memory mới: EGC(F) không tệ hơn F có ý nghĩa | 0 bộ kém có ý nghĩa (dev) | ≥ 1 | JB1 |
| HB4 | EGC(F*) đạt tiêu chí G2 cũ so với TFM | 0 kém có ý nghĩa, ≥ 20 % tốt hơn | có thua có ý nghĩa hoặc < 5 % thắng | JB1 (dev), JB2 (holdout mới) |
| HB5 | Lợi thế theo d (H21) còn với F* | độ dốc EGC(F*) ít phụ thuộc d hơn F* (như J3.5) | không khác | JB3 |
| HB6 | G vẫn ngoại suy tốt hơn F* (H09/H15) | ood_gap(EGC) < ood_gap(F*) trên ≥ 3/4 bộ J2.4 và SYN-SHIFT | ≤ 1/4 | JB4 |
| HB7 | Memory mở rộng (M6) giữ độ chính xác | n = 50 000 < 30 phút, RMSE trong 3 % bản chính xác ở n = 20 000 | không | JB5 |
| HB8 | Phân loại C1 thu hẹp MEM-LOGIT | clf_mem_gap trung vị giảm ≥ 50 % so với J3.4 | không giảm | JB1 |
| HB9 | Tính hợp lệ không đổi với memory mới | false consolidation ≤ α + 3 SE (null, redund, heavy_tail) | vượt | JB-V |

## 5. Thí nghiệm (thứ tự, chi phí ước tính từ số đo thật)

0. **Tiền đề (bắt buộc, trước JB0):**
   - Sửa lỗi J3.1 *duplicates* (tỉ lệ hợp nhất sai 0.175 > 0.096): chia S/V theo nhóm bản ghi trùng (hash hàng) hoặc khử
     trùng trước khi tách; chạy lại J3.1 với giao thức mới (job mới, không phân tích lại J3.1 cũ).
   - Đóng version gap (J3.3): chạy lại J1.1–J1.4, J1.6, J1.7 (ghim mặc định cũ b883d7921697), J1.5, J2.0, J2.2, J2.3, J2.4, J2.6, J2.7, J3.1, J3.5 trên code đã commit (sửa `J3_3._cmp/_key` trước), rồi J3.3 lại.
   - Đóng băng **holdout mới**: 10 bộ J3.2 đã bị đọc kết quả nên KHÔNG còn là holdout. Đề xuất: 4 bộ TabArena đủ điều kiện chưa dùng ở đâu
     (Bank_Customer_Churn, coil2000_insurance_policies, physiochemical_protein, superconductivity; concrete_compressive_strength
     là bộ J1.5 nên loại) + bộ OpenML-CTR23/CC18 chưa dùng (không phải 6 bộ CTR23 của J1.5, không phải 4 bộ CTR23 của J2.4 — 44990, 44984, 44993, 44989 —, không phải 6 bộ CC18 của J2.6), chọn ngẫu nhiên seed mới, ghi
     `bench/frozen_lists.json` + manifest sha256 trước khi chạy bất kỳ JB nào.
1. **JB0 — memory bake-off (chẩn đoán, không gate cứng):** memory-only của M0–M7 (+ C1 cho nhị phân) trên 20 bộ dev, cùng
   split/regime J2.1 (n ∈ {500, 2000, 10000}, 3 split), đo: điểm so với TFM, thời gian, RAM, và khả năng học phần dư OOF
   (bộ tăng cường add/low/full với η chọn trên holdout nội bộ — tái dùng `experiments/jobs/J3_4.py`). Ước tính: M0 tương
   đương nhánh kernel J2.1 (đo thật: 3 shard song song × ~34 phút ⇒ ~34 phút wall, 1.7 h tổng thời gian shard (mỗi shard 1 worker) trên Kaggle 4 vCPU cho 20 bộ); M1/M3 ×3–5; M4 cần GPU (forward TabICL, giây/bộ). Luật chọn F*
   (khoá trước): nhỏ nhất trung vị rel gap với ràng buộc tuyến tính + chi phí ≤ 10× TFM; hoà ⇒ chọn rẻ hơn.
2. **JB-V — hợp lệ với F*:** J1.2 + J3.1 (đã sửa) với F* (null n = 500/2000, redund, heavy_tail, duplicates). Chặn JB1 nếu FAIL.
3. **JB1 — EGC(F*) trên dev:** HB3, HB4 (dev), HB8; báo số bước, consolidation part, lesion.
4. **JB2 — xác nhận trên holdout mới** (chỉ khi JB1 đạt HB3 và HB4-dev): đúng luật G2/G3, một lần, không chọn biến thể.
5. **JB3 — thang d (H21) với F*:** lặp J3.5 (d = 5/20, n = 500–4000) thay memory.
6. **JB4 — ngoại suy:** lặp J2.4 (4 bộ dịch chuyển thật) + SYN-SHIFT của J1.4 với F*.
7. **JB5 — mở rộng:** M6 trên F* ở n = 20 000/50 000/100 000 (lặp J2.8x).

Điểm dừng (kill criteria, đặt trước):
- HB1 bác bỏ (mọi memory tuyến tính > 15 % sau TFM) ⇒ dừng Q-B, chuyển Q-B′: báo cáo EGC như lớp cấu trúc có chứng nhận cho
  memory rẻ (d lớn/n nhỏ, ngoại suy, giải thích), không tuyên bố cạnh tranh SOTA.
- HB2 ủng hộ mạnh và F* gần TFM nhưng 0 bước ⇒ kết luận "EGC không thêm gì cho memory mạnh" (kết quả âm có giá trị, ghi
  như đã chạy).
- JB-V FAIL ⇒ dừng, sửa, không chạy JB1.

## 6. Thay đổi code cần làm (ước lượng)
- `ecl/memory_*.py`: lớp mới cùng giao diện `weights(Xq)` (ALGORITHM_SPECIFICATION "Giao diện bộ nhớ"); `EGC(memory=...)`
  nhận factory thay vì cố định `KernelMemory`; refit/lesion/novelty giữ nguyên.
- Mọi tối ưu `ecl/` qua `tests/test_equivalence.py` (M0 phải bit-identical bản hiện tại).
- Lưu ý: split phân loại phân tầng theo y (đọc y_V) — test I2 phải cố định split (`ecl/egc_clf.py:156`). Nyström chưa từng được cài (§19.3 spec yêu cầu khi n_S > 8000) ⇒ M6 là code mới. Chế độ chứng nhận monotone (`recertify("monotone")`) đã cài nhưng chưa đánh giá — thử cùng JB1 vì trần 32 bước và lưới checkpoint {1,2,4,…,32} đang ràng buộc.
- Test bắt buộc cho mỗi memory: y_V không đổi đường đi (như `tests/test_egc_tfm_clf_offset.py`), 0 bước ⇒ refit = memory-only.
- M4: hàm trích φ từ TabICL (offline wheel `tabicl==2.2.1` trong dataset @ASSETS), kiểm φ không phụ thuộc y (đổi y ⇒ φ y hệt).
- M5: so Jacobian-W với telescoping chính xác (D-007) trên SYN-MIX: sai số Δ ≤ 1e-3 tương đối mới dùng.
- Jobs: `experiments/jobs/JB0.py`…`JB5.py` theo mẫu `units()/run()/reduce()`; `ops/make_plan.py` thêm shard.

## 7. Liên hệ backlog/ý tưởng gốc
D16 (rank), D18 (nén ngữ cảnh), D21 (metric RFM/witness — plan đã ưu tiên sau D-009), D23 (khối do memory gợi ý), I09, I11,
I13, I37, I38, I39, I40, I46. Ý tưởng mới của tài liệu này: M4 (embedding TFM không nhãn làm kernel), M5 (TFM tuyến tính
hoá bằng Jacobian nhãn), HB2 (đo đường biên độ chính xác ↔ chỗ cho G).

## 8. Ghi chú bổ sung sau kiểm toán lần 3 (2026-12-12)
- **Trần chi phí "≤ 10× TFM" của HB1/Q-B có lẽ không đạt được với memory kernel:** J2.8 memory-only kernel vs TFM: 22 s vs
  0.9 s ở n = 5k (≈ 24×), 1150 s vs 1.5 s ở n = 20k (≈ 745×) — và so khác phần cứng (CPU 4 vCPU vs RTX). Trước khi khoá JB0
  phải định nghĩa luật chi phí cùng phần cứng (ví dụ cả hai trên RTX, hoặc so với TFM CPU), hoặc nới trần có lý do.
- **J3.4 trộn cỡ mẫu:** capture/steps của J3.4 dùng n = min(2000, pool) còn cột gap lấy từ J2.1 (n = 500 với bộ nhỏ) — ví dụ
  airfoil 0 bước ở J2.1 nhưng 11.7 ở J3.4. Thiết kế HB2 phải đo memory gap và gain_low ở CÙNG n.
- **Chạy lại để đóng version gap phải ghim mặc định cũ:** J3.3 chạy J1.2/J1.3 ở HEAD với mặc định f3ea541fbf42
  (novelty_gate = false) trong khi bản gốc dùng b883d7921697 ⇒ 0/8, 0/32 lẫn hai nguyên nhân. Danh sách version gap cần chạy
  lại: J1.1/J1.2/J1.3, J2.0, J3.1, J3.5, J1.5, J2.6 (job gate), J1.4, J1.6, J1.7 (nền D-004/D-005, mặc định cũ), J2.2, J2.3, J2.4 (code_sha "?"), J2.7.
- **HB2 hiện là giả thuyết.** Thăm dò hậu nghiệm trên 30 ca kernel J3.4: Spearman(memory gap, gain_low) ρ = 0.67 (p = 6e-5),
  gain_full ρ = 0.74 (p = 3e-6) — cùng chiều HB2 nhưng n trộn, một loại memory; JB0 phải đo ở cùng n, nhiều memory; "memory mạnh ⇒ G ≈ 0" mới chỉ đúng cho TFM ở n cố định.

## 9. Sửa giao thức đề xuất sau kiểm toán vòng 5 (PHẢI xử lý trước khi khoá)
- **HB1 gần như không thể bác bỏ:** chỉ bác bỏ khi mọi ứng viên > 15 % sau TFM, nhưng M0 hiện đã ≈ +10 % trung vị và M1 tổng quát
  hoá M0 ⇒ điểm dừng "HB1 bác bỏ" thực tế không bao giờ kích hoạt. Cần ngưỡng bác bỏ so với M0 (ví dụ không ứng viên nào cải thiện
  ≥ x % so với M0) và trần chi phí cùng phần cứng (§8).
- **HB2 không chẩn đoán được:** gộp "(bộ × memory)" sẽ gần như tự đạt vì dữ liệu J3.4 một memory đã cho ρ = 0.67 thuần giữa các bộ.
  Cần kiểm TRONG từng bộ (qua các memory) hoặc tương quan riêng phần khử hiệu ứng bộ.
- **HB3/HB4 dùng lại luật "0 kém có ý nghĩa"** — với bootstrap 3 ô sai số loại I ≈ 25 %/bộ (HANDOFF §7 mục 7) và chênh lệch 3.7e-15
  từng bị tính "kém" ⇒ HB3 dễ bị "bác bỏ" bởi nhiễu. Cần số ô tối thiểu, kiểm định dấu/hoán vị và margin tối thiểu.
- **HB6 dùng ood_gap** — thưởng cho việc kém trong miền (kings_county, HANDOFF §3.5). Dùng RMSE OOD tuyệt đối (và ratio) song song.
- **Lệch nội bộ:** HB9 thiếu duplicates (và grouped) dù JB-V chạy duplicates — ca đã FAIL; HB8 là thước đo memory-only nhưng gán cho
  JB1 thay vì JB0; JB0 gọi là "không gate cứng" nhưng điểm dừng HB1 treo vào nó; chi phí JB0 ("M0 ≈ nhánh kernel J2.1, 34 phút") là
  cả nhánh EGC kernel, không phải memory-only, và chưa tính bộ dò kiểu J3.4 mà JB0 cũng cần; `J3_4.py` gắn cứng 2 nhánh hiện có ở
  n = min(2000, pool) ⇒ không "tái dùng" được nếu không refactor.
- **M5 (TFM tuyến tính hoá) chưa chứng minh khả thi:** W·h cần một tích Jacobian–vector cho mỗi ứng viên mỗi bước; TabICL gọi qua
  `_batch_forward` trên numpy (`ecl/memory_tfm.py:72–89`), nhãn bị z-score (`_zscore_cols`, phi tuyến theo y), AMP bật mặc định ⇒ chi
  phí có thể bằng hoặc hơn 8–44× của telescoping.
- **Ý tưởng nền nên dẫn:** I19 (cấu trúc ngoại suy / bộ nhớ nội suy) cho Q-B′; I43 (trần nhiễu) cho thước đo MEMORY-OPTIMAL; I03 đã
  được J2.1/J2.1c trả lời. Nhãn MEMORY-OPTIMAL/NO-LOW-DIM của J3.4 mô tả bộ dò HGB, không phải dữ liệu (HANDOFF §3.6).
