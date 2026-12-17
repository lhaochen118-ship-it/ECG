# ECG VECTOR (V7.0 package) — negative findings (2026-12-16/17)
- VEC-N1: Chứng chỉ chính (population mode) triển khai 0/100 unit thật, cả lưới R × ε (12 arm), vec_ball, vec_const_phi → R3-03 NEG (0/8, cần ≥ 5/8), R3-05 NEG; GATE_W3 FAIL; W4 không chạy. D-033: FAIL (hiệu dụng), hợp lệ còn nguyên.
- VEC-N2 (chẩn đoán hậu kiểm, results/w3_diag/DIAG.md): trên temporal, số hạng population (Hoeffding theo range 1, T5) .33–.54 = 35–900× gain plug-in tốt nhất (.0006–.0093); các penalty khác cộng lại ≈ .013–.015. Cần m ~ 2.4e6 để 2t_b < .005 → cần cận thích nghi phương sai (EB / betting).
- VEC-N3: Trên 6 task IID, gain ước lượng trên V ≤ 0 với mọi ứng viên (oracle TE gain ≤ .0004) → bỏ phiếu trắng là đúng; retrain không chứng nhận thắng nhẹ (giống V5–V7).
- VEC-N4: V2-06 M2 (ngoại suy) power .708 < .8 ở n_V 500 (.988 ở 1000).
- VEC-N5: Biến thể population có kẹp range (M_k = q.995|d| ≈ .35–.40 bike) vẫn 0 triển khai; colopt (T8) yếu (M2 probe 0); selector A.1 kém coord trên select (.35 vs .78).
- VEC-N6 (vận hành): cvxpy DPP Parameter (m × K) trong norm-1 tốn O(m²) bộ nhớ → OOM; multiprocessing.Pool treo khi worker bị OOM kill. Đã sửa (ProcessPoolExecutor + giảm worker).
- VEC-N7: Novelty: cấu trúc bias tuyến tính + nhiễu đã có (Armstrong–Kolesár, Hirshberg et al.); T12 (tách biệt mẫu) còn OPEN.
