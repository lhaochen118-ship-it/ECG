# Kế hoạch hoàn tất trong 7 giờ (lập 2026-12-11 ~16:55Z, hạn ~23:55Z)

## 1. Hiện trạng
- Xong: wave 1 (J1.1–J1.7), J1.5 (G1c FAIL chỉ ở vế HGB → tiếp tục theo fail_action, D-009), J2.7 (FAIL theo luật).
- Đang chạy: J2.0cpu ×3, J2.2 ×2, J2.3, J3.1 ×2, J3.5 trên Kaggle CPU; J2.6 cục bộ (khoá giao thức D-010).
- GPU: chỉ **e03** chắc chắn có RTX PRO 6000 (Blackwell 95 GB, 48 CPU, 185 GB RAM). e01: probe RTX còn QUEUED
  (dự án khác dùng 1 GPU). e02: NO_GPU 2 lần (TIER-COOL, QL-A51).

## 2. Khối lượng còn lại (ước lượng của plan)
| Job | Tài nguyên | Phụ thuộc |
|---|---|---|
| J2.0 GPU (G1d) | 2 GPU-h | — (code xong) |
| J2.1 (G2) | **40 GPU-h** | G1d, defaults chốt sau J2.2 |
| J3.2 (G3, holdout) | **20 GPU-h** | giao thức J2.1 khoá |
| J2.8 | 1 GPU-h + 2 CPU-h | J2.0 |
| J2.4 | 4 CPU-h | G1c |
| J3.3 / J3.4 / J3.7 | 10 / 2 CPU-h / viết | cuối |
| J2.5 (LLM, tuỳ chọn) | API LLM | — |

CPU (≈ 25 CPU-h): 15 slot CPU (3 tài khoản × 5, trừ phần dự án khác) + 4 vCPU cục bộ → ≈ 2–3 h, chạy song song,
không nằm trên đường găng. **Đường găng = GPU: J2.0 → J2.1 → J3.2 ≈ 62 GPU-h.**

## 3. Đòn bẩy rút thời gian
1. **Thêm slot GPU** (quyết định lớn nhất): e01 + e02 bật RTX được thì có 5 slot (e01 còn 1, e02 2, e03 2),
   thay vì 2.
2. **Gói nhiều tiến trình trên một GPU**: TabICL v2 nhỏ, mà card có 95 GB → 3–4 worker/GPU, LPT theo cỡ dataset.
3. **Telescoping** (D-007): chi phí EGC-TFM ≈ (log2 T + 4) cột trong một forward. Hệ số chi phí thật đo ở J2.0
   GPU, rồi chia lại shard J2.1/J3.2 theo số đo đó (không theo ước lượng 40 h).
4. **J3.2 chạy đầu cơ song song với J2.1** (kiểu D-003): khoá giao thức J3.2 bằng commit ngay khi defaults chốt;
   kết quả chỉ được nhận nếu G2 PASS với cùng defaults_hash. Tiết kiệm trọn thời gian J3.2.
5. **Dùng 48 CPU của phiên RTX** khi slot GPU đang chờ gate: đẩy J2.2/J3.3 (nặng CPU) vào đó, xong trong ~15 phút.
6. Job < 10 phút chạy cục bộ (D-001); slot trống → đẩy ngay (kq, ≤ 30 s); gate PASS → chạy luôn (T10).

## 4. Lịch (UTC)
| Thời gian | GPU | CPU / cục bộ | Agent (code) |
|---|---|---|---|
| 16:55–17:40 | đẩy J2.0 GPU ×2 lên e03 | wave hiện tại; J2.6 cục bộ | @ASSETS (wheel tabicl + ckpt qua dataset) |
| 17:00–18:15 | J2.0 chạy → G1d | J2.2 xong → chốt defaults (I6) | đóng băng danh sách TabArena (seed 2026, ≈20 dev + ≈10 holdout), build npz → dataset assets v2; viết J2.1/J3.2/J2.4/J2.8, test_invariants |
| 18:15–18:30 | — | — | **khoá giao thức J2.1 + J3.2 bằng commit** |
| 18:30–21:30 | J2.1 (mọi slot, 3–4 proc/GPU) + J3.2 đầu cơ | J2.4, J2.8-CPU, J3.3 (chạy lại từ clone sạch) | merge dần, J3.4 |
| 21:30–23:00 | dư → chạy lại shard lỗi | — | G2/G3, J3.4, J3.7 (kiểm toán tuyên bố, báo cáo), STATE |
| 23:00–23:55 | đệm cho QUEUED / NO_GPU / retry | | |

## 5. Ba kịch bản
- **A. Chỉ e03 (2 GPU):** 60 GPU-h / (2 × 3 proc) ≈ 10 h → **không kịp** 7 h (thiếu ~3 h).
- **B. Có thêm RTX trên e01/e02 (5 GPU):** 60 / (5 × 3) ≈ 4 h → **kịp**, còn ~1 h đệm. *(khuyến nghị)*
- **C. Không thêm GPU nhưng phải kịp 7 h:** cần thu gọn J2.1 (ví dụ 5 thay vì 10 fold, hoặc ít dataset dev hơn).
  Đây là thay đổi giao thức nên chủ dự án quyết định; phải ghi DECISIONS và khoá trước khi chạy.
- Dù kịch bản nào: nếu số đo J2.0 GPU cho thấy chi phí thật thấp hơn nhiều so với ước lượng, A có thể vẫn kịp.
  Lịch sẽ được tính lại lúc ~17:45.

## 6. Cần chủ dự án quyết
1. Bật RTX cho e01/e02 trên giao diện Kaggle: xác minh số điện thoại, bấm Join/Accept rules của competition
   `generalist-gaming-agent`, mở thử một notebook xem có chọn được RTX PRO 6000 không.
2. TabPFN-2.5: chấp nhận licence (thêm bộ nhớ thứ hai) hay chỉ dùng TabICL-v2 (mặc định, nhanh hơn).
3. Nếu không thêm GPU: có cho thu gọn J2.1 (kịch bản C) không.
4. J2.5 (khối do LLM đề xuất, tuỳ chọn, cần API): mặc định bỏ.
5. J3.1 "duplicates" xếp vào iid hay non-iid; J2.7 dùng precision chặt hay theo đặc trưng (đã chạy, FAIL theo luật
   chặt; chỉ ghi chú, không đổi luật sau khi đã đọc kết quả).
