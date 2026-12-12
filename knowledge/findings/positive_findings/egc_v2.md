# Kết quả dương — EGC v2.0 (Evidence-Gated Consolidation), repo ECG

Nguồn tổng: `docs/HANDOFF.md`; số liệu gốc `results/<job>/status.json`; quyết định `state/DECISIONS.md`.

### H01 — E-process mixture-betting giữ sai số loại I anytime ≤ α dưới null xấu nhất
- **Bằng chứng:** J1.1, 6 bộ sinh null × 2000 lần: tỉ lệ bác bỏ 0.000–0.022 ≤ 0.0646 (α + 3SE, α = 0.05); power 0.9945.
- **Độ tin cậy:** cao (2000 lần/bộ). **Hàm ý:** engine chứng nhận dùng lại được cho mọi hướng sau (kể cả D26 kiểm toán SOTA).
- **Nguồn:** `results/J1.1/status.json`.

### H02/H03 — Cổng hợp nhất không hợp nhất sai trên dữ liệu i.i.d., kể cả khi bộ nhớ đã biểu diễn tín hiệu (REDUND)
- **Bằng chứng:** J1.2: null n500/n2000 0/200, redund n500/n2000 0/100 (0 bước); chạy lại với mặc định D-004 vẫn 0. J3.1 heavy_tail 0/200.
- **Độ tin cậy:** cao cho mẫu độc lập không trùng hàng (xem âm: duplicates). **Hàm ý:** Δ = h − W h khử trùng lặp đúng (Mệnh đề 10).
- **Nguồn:** `results/J1.2/`, `results/confirm/J1.2_D004/`, `results/J3.1/`.

### H04/H18 — EGC không tệ hơn có ý nghĩa so với bộ nhớ của chính nó trên dữ liệu thật, và thường tốt hơn khi có bước chứng nhận
- **Bằng chứng:** J1.5 hồi quy 6/6 (airfoil 2.215 vs 2.384, california 52 076 vs 59 227, concrete 5.22 vs 5.66); J2.6 phân loại 6/6
  (banknote 0.031 vs 0.131, spambase 0.151 vs 0.243). Thăm dò J3.4 trên TabArena: kernel 30 bộ kém 0/30 (1/30 theo luật là nhiễu 3.7e-15), tốt 12/30; nhị phân 22 bộ kém 0/22, tốt 10/22. Holdout J3.2: 0/10 kém, 8/10 tốt. Ước lượng điểm có lúc kém rất nhẹ (J1.5 wine +0.00077). Hàng không tái lập ở J3.3: J1.5 31/40 so với rows công bố, chỉ 1 hàng EGC (concrete split1), J2.6 không hàng EGC nào.
- **Độ tin cậy:** cao (J1.5/J2.6, luật khoá); trung bình cho phần thăm dò (sau khi thấy dữ liệu). **Hàm ý:** an toàn để đặt G lên bất kỳ memory tuyến tính nào.
- **Nguồn:** `results/J1.5/`, `results/J2.6/`, `results/J3.4/failures.md`.

### H11 — Amnesia phân bậc: tổn hại khi cắt memory giảm theo lượng hợp nhất ở SNR thấp-vừa
- **Bằng chứng:** J1.7 σ = 0.5: 1.56 → 0.18 → 0.06 (k = 0, T/2, T); σ = 1: 1.40 → 0.39 → 0.04; σ = 4 phẳng 0.55 (tầm thường: T = 0, không có gì hợp nhất).
- **Độ tin cậy:** trung bình (tổng hợp). **Nguồn:** `results/J1.7/`.

### H22 — Ở SNR thấp, hợp nhất toàn phần không cổng tệ hơn có cổng
- **Bằng chứng:** J1.3 σ = 4: EGC 1.658 vs EGC-path 1.882. **Nguồn:** `results/J1.3/`.

### H23 (+ tín hiệu H14) — Refit có giá trị đo được; cross-fit trung thực có tín hiệu
- **Bằng chứng:** J2.2 (7 bộ): no_refit +10.7 % (CI 4.0–18.2 %); naive_oof ngoại suy SYN-MIX +47.6 % (1 bộ tổng hợp × 3 split; trong vùng CI chứa 0); beta0 ngoại suy +22.7 % (novelty_gate = false) — MÂU THUẪN với J1.6 (novelty_gate = true: β = 0 ngoại suy tốt hơn, xem âm H07) ⇒ không dùng làm bằng chứng cho β; không biến thể nào thắng mặc định (Holm) — nhưng luật này không thể bác bỏ (p Holm ≥ 0.078 với 7 bộ), nên 'ủng hộ H14' là vô nghĩa; no_gate tốt hơn TB 5 %.
- **Hàm ý:** giữ cross-fit trung thực (Mệnh đề 8) và refit trong mọi biến thể memory mới. **Nguồn:** `results/J2.2/`.

### H20 — Chạy được tới n = 20 000 dưới 30 phút; EGC-TFM tới 50 000
- **Bằng chứng:** J2.8: kernel EGC 1 517 s/19 GB, EGC-TFM 76 s, TFM 1.5 s, HGB 0.6 s; J2.8x: EGC-TFM n = 50k 591 s; số mũ thời gian kernel 1.71, EGC-TFM 1.27 (trộn phần cứng: n ≤ 20k Kaggle 4 vCPU, 50k host RTX 48 CPU — không phải luật mở rộng sạch). Độ chính xác: EGC-TFM = TFM, kernel EGC ≈ HGB, TFM ~2× tốt hơn kernel EGC trên SYN-MIX.
- **Nguồn:** `results/J2.8/`, `results/J2.8x/`.

### NEW-20261212-1 — EGC dốc hơn memory kernel trên cấu trúc cộng tính (độ dốc log-log) — nhưng do thư viện khối, không do memory
- **Bằng chứng:** J2.3: SYN-MIX EGC −0.39 vs memory −0.18; SYN-ADD −0.39 vs −0.035 (gain 23/57/72 %). J3.5 d = 20: memory 0.569 → 0.522 (n 500 → 4000), EGC 0.307 → 0.158.
- **Cảnh báo:** ECL-v1 (không memory) dốc hơn ở MIX (−0.465 vs −0.391), gần bằng ở ADD (−0.342 vs −0.394) ⇒ hiệu ứng là của thư viện khối cộng tính; SYN-ADD cộng tính theo thiết kế; độ dốc từ 3 điểm; J3.5 CI chồng nhau (0.075–0.189 vs 0.167–0.198).
- **Độ tin cậy:** thấp–trung bình (tổng hợp, 5 seed). **Hàm ý (giả thuyết):** chế độ có giá trị của EGC là memory rẻ/yếu trước cấu trúc thấp chiều (hướng b, Q-B′).
- **Nguồn:** `results/J2.3/`, `results/J3.5/`.

### NEW-20261212-2 — Chẩn đoán: thất bại so với TFM là do memory, không do cơ chế hợp nhất
- **Bằng chứng:** J3.4: 26/26 ca nhánh kernel MEM-KERNEL (phần hợp nhất ≤ 0.01, thường âm tới −0.16); TFM nhị phân 14 MEM-LOGIT.
- **Hàm ý:** hướng (b) `docs/DIRECTION_B_STRONGER_MEMORY.md`. **Nguồn:** `results/J3.4/failures.md`.

### NEW-20261212-3 — Bảng kết quả tái lập được từ dữ liệu raw (clone sạch)
- **Bằng chứng:** J3.3 phần B 21/21 bảng giống hệt; phần A J3.2 72/72, J2.1 70/72 (2 hàng không khớp). **Nguồn:** `results/J3.3/`.
