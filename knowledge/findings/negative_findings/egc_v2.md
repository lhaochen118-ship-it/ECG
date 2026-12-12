# Kết quả âm — EGC v2.0 (Evidence-Gated Consolidation), repo ECG

Nguồn tổng: `docs/HANDOFF.md`; số liệu gốc `results/<job>/status.json`; quyết định `state/DECISIONS.md`.

### H12/C4 — EGC (kernel hoặc TFM) không theo kịp TFM (TabICL v2) trên TabArena (G2, G3 FAIL)
- **Bằng chứng:** J2.1 20 bộ dev: kernel EGC kém có ý nghĩa 17/20, tốt 0/20 (+2 % đến +106 %); EGC-TFM kém 9/20, tốt 1/20 — 'tốt 1/20' là healthcare_insurance_expenses, 0 bước, rel −1.2e-7 ⇒ nhiễu số, không phải cải thiện.
  J3.2 10 bộ holdout: kernel EGC kém 9/10; EGC-TFM kém 8/10, tốt 0.
- **Độ tin cậy:** cao (luật khoá D-012/D-013). **Hàm ý:** không công bố (D-014); xem nguyên nhân J3.4.
- **Nguồn:** `results/J2.1/`, `results/J3.2/`.

### NEW-20261212-4 — Memory TFM không để lại phần dư học được ⇒ 0 bước chứng nhận
- **Bằng chứng:** J2.0 0 bước mọi ô; J3.4 MEMORY-OPTIMAL 16/17 ca tfm; J2.1c (memory = logit TabICL gốc) 121/123 unit 0 bước, ≈ TFM (|rel| theo bộ ≤ 1.3e-7, trừ credit_card 2.7e-4; AUC theo unit lệch tới 3.4e-3).
- **Hàm ý:** phù hợp (không chứng minh) với Mệnh đề 12(b) — ở n cố định, không cho thấy R(u⁰)→R*. Giả thuyết "memory càng mạnh, gain càng nhỏ" (HB2) chưa kiểm; là căng thẳng trung tâm của hướng (b).
- **Nguồn:** `results/J2.0/`, `results/J3.4/`, `results/J2.1c/`.

### H02/C1 (duplicates) — Bản ghi trùng (cặp sinh đôi, không i.i.d.) phá tính hợp lệ của cổng (vi phạm giả thiết, không phải phản ví dụ Định lý 6)
- **Bằng chứng:** J3.1 duplicates: tỉ lệ hợp nhất sai 0.175 > 0.096 (29.4 bước TB; 93.5 % lần chạy có chứng nhận). Grouped/heavy_tail 0.
- **Độ tin cậy:** cao (200 lần). Cơ chế nghi ngờ (chưa kiểm): hàng trùng ở cả S và V. **Hàm ý:** tách S/V theo nhóm trùng trước mọi job mới.
- **Nguồn:** `results/J3.1/`.

### H05/C3 — Lượng hợp nhất không giảm đơn điệu theo nhiễu (Go-CLS bị bỏ, D-006)
- **Bằng chứng:** J1.3 bước σ 0.5/1/4 = 14.4/17.6/0. **Nguồn:** `results/J1.3/`.

### H06/C6 — Lợi ích không chắc cực đại ở n vừa (MIX n5000 chạm trần 32 bước ⇒ cực đại có thể là giả)
- **Bằng chứng:** J2.3: SYN-MIX cực đại gain tuyệt đối ở n = 1000 (0.523 vs 0.429 ở 5000) nhưng SYN-ADD tăng tới 5000 (0.134/0.310/0.375). **Nguồn:** `results/J2.3/`.

### H07, H08/C5 — β pha trộn và cổng mới lạ không cải thiện ngoại suy
- **Bằng chứng:** J1.6 β = 0.5 ngoại suy kém β = 0 (0.773/1.035 vs 0.742/1.009); J1.4 cổng mới lạ làm ngoại suy tệ hơn 2.1–2.9 %;
  J2.2 bật novelty +3.7 % (CI 1.3–6.8 %). **Nguồn:** `results/J1.4/`, `results/J1.6/`, `results/J2.2/`.

### H09 — Không thu hẹp rõ khoảng cách OOD trên dịch chuyển thật
- **Bằng chứng:** J2.4 2/4 theo ước lượng điểm, mọi CI chứa 0 (brazilian_houses −28/15 390, health_insurance ≈ hoà; cps88wages hoà, kings_county ood_ratio 1.41 vs 1.26 nhưng RMSE OOD tuyệt đối EGC 182 954 vs memory 207 798 — tốt hơn; cả 4 bộ RMSE OOD EGC ≤ memory).
- **Nguồn:** `results/J2.4/`.

### H10 — Kernel EGC thua HGB > 10 % ở một nửa bộ CTR23
- **Bằng chứng:** J1.5 3/6 (airfoil 1.22×, concrete 1.19×, energy 1.26×). **Nguồn:** `results/J1.5/`.

### H19 — Khối được chứng nhận không phải thành phần thật
- **Bằng chứng:** J2.7 precision thành phần 0.40 (n1000) / 0.29 (n5000), theo feature 0.89/0.82, Jaccard ổn định 0.18; khớp cảnh báo "đi nhờ" ở mức đoạn (Mệnh đề 6).
- **Hàm ý:** không bán G như công cụ khám phá quy luật. **Nguồn:** `results/J2.7/`.

### H21/C7 — Độ dốc học của EGC vẫn phụ thuộc d
- **Bằng chứng:** J3.5 thay đổi độ dốc d5→d20: EGC +0.13 (CI 0.08–0.19), memory +0.18. Luật FAIL. "EGC ít phụ thuộc hơn memory" chỉ là ước lượng điểm (0.134 vs 0.183), CI chồng nhau; tiêu chí bác bỏ H21 ("không khác") cũng không đạt ⇒ H21 chưa kết luận. **Nguồn:** `results/J3.5/`.

### G1d — EGC-TFM quá đắt
- **Bằng chứng:** J2.0 chi phí 8.3–43.5× TFM (> 10 ở 4/7 ô; CPU: 8.33/11.7/8.45; RTX: 16.53/9.05/16.15/43.54 ⇒ GPU 3/4); diff california 1.30 tuyệt đối (CPU n = 3000; GPU 1.56/2.00). **Nguồn:** `results/J2.0/`.

### NEW-20261212-5 — Cổng có thể quá bảo thủ ở n nhỏ
- **Bằng chứng:** J2.2 no_gate rel −5.3 % (CI −11.1 %…−0.6 %; energy −20 %, airfoil −12 %), Holm p = 0.47 ⇒ không "thắng" theo luật. **Độ tin cậy:** thấp (7 bộ, do energy/airfoil kéo; J1.3 cổng thắng không-cổng ở mọi σ; Mệnh đề 5 chỉ là phác thảo, chưa định lượng). **Hàm ý:** D19/I17. **Nguồn:** `results/J2.2/`.

### NEW-20261212-6 — Luật "có ý nghĩa" bằng CI bootstrap biến sai số số thành kết luận
- **Bằng chứng:** J2.1c chênh lệch 5e-10–2.5e-8 (và J3.4 thăm dò QSAR/Fitness 1e-15) được gắn "kém/tốt có ý nghĩa" (dev 1/3, holdout 3/2). **Hàm ý:** giao thức sau thêm margin tuyệt đối tối thiểu. **Nguồn:** `results/J2.1c/`.

### NEW-20261212-7 — Tái lập: 8/10 job gate có version gap
- **Bằng chứng:** J3.3: J1.1–J1.3 (-wip), J2.0/J3.1/J3.5 (-dirty), J1.5/J2.6 (code đổi); J1.2 0/8, J1.3 0/32, J2.0 0/4 khớp ở HEAD (J2.0 0/4 chỉ do trường thời gian, J1.3 phần lớn do `_key` thiếu `k` — lỗi bộ so sánh, HANDOFF §6); J2.1 2 dòng jm1 lệch (EGC 4.1e-6, EGC-cert 1.6e-5 tương đối).
- **Hàm ý:** luôn commit trước khi chạy; dung sai kernel CPU 1e-6 quá chặt. **Nguồn:** `results/J3.3/status.json`.

### NEW-20261212-8 — CI bootstrap percentile trên ít ô thổi phồng sai số loại I
- **Bằng chứng:** mô phỏng `bench/stats.boot_ci` không hiệu ứng: 25 % / 13 % / 11 % "có ý nghĩa" ở 3 / 6 / 9 ô (danh nghĩa 5 %); J2.1c
  quan sát 4/5 cờ vs kỳ vọng may rủi ≈ 2.4/1.5; 7/17 bộ kernel "kém" ở G2 chỉ 3 ô (G2 không đổi). Đây là nguyên nhân chính của NEW-6.
- **Hàm ý:** giao thức sau dùng số ô tối thiểu + kiểm định dấu/hoán vị + margin. **Nguồn:** `bench/stats.py:23–30`, HANDOFF §7, §15.

### NEW-20261212-9 — Bộ so sánh tái lập J3.3 có 4 lỗi
- **Bằng chứng:** `_cmp` không bỏ trường *_time (J2.0 0/4 giả); `_key` thiếu `k` (J1.3 lesion so nhầm); `orig.setdefault` theo thứ tự
  thư mục (J1.5 so với shard không dùng: 33/40 báo vs 31/40 thật); `_version` bỏ qua module job. **Hàm ý:** kiểm bộ so sánh trên một
  lần chạy lại giống hệt trước khi tin. **Nguồn:** `experiments/jobs/J3_3.py`, HANDOFF §6, §15.
