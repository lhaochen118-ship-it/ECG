# STATE (cập nhật 2026-12-11 16:20 UTC)

## Gate
| Gate | Job | Kết quả | Ghi chú |
|---|---|---|---|
| G0 | J1.1 | PASS | mọi null ≤ α+3SE; power 0.9945 |
| G1a | J1.2 | PASS | 0/600 hợp nhất sai; chạy lại với mặc định D-004: vẫn PASS (results/confirm/J1.2_D004) |
| G1b | J1.3 | FAIL | bước chứng nhận σ 0.5/1/4 = 14.4/17.6/0 (không đơn điệu) → bỏ khung Go-CLS, huỷ J3.6 (D-006) |
| — | J1.4 | NOT_SUPPORTED | novelty gate không giúp ngoại suy → mặc định novelty_gate=false (D-004) |
| — | J1.6 | MIXED | giữ β=0.5 (D-005) |
| — | J1.7 | SUPPORT | tổn hại lesion giảm theo k ở σ thấp |
| G1c | J1.5 | đang chạy (Kaggle CPU, 1/2 shard xong) | 6 bộ OpenML-CTR23 đóng băng (D-002) |
| G1d | J2.0 | chờ | EGC-TFM (TabICL-v2) khớp TFM gốc 4.8e-6 khi 0 bước (smoke CPU) |

## 3 việc tiếp theo
1. J1.5 xong → merge G1c → J2.2/J2.3/J2.4/J2.6 (CPU Kaggle).
2. J2.0 trên Kaggle CPU (n ≤ 3000, plan cho phép) trong khi chờ RTX; phần n=10000 cần GPU.
3. Viết J2.2, J2.4, J2.6, registry TabArena (seed 2026) đóng băng trước J2.1.

## Blocker
- **RTX PRO 6000:** e01, e02 xin RTX nhưng nhận máy CPU (`ECG_NO_GPU`, image `kaggle-images/python`, QL-A51);
  e02 đang TIER-COOL 2 h; e03 đang thử. Cần chủ tài khoản kiểm tra trong giao diện Kaggle (verify điện thoại, accept
  luật cuộc thi generalist-gaming-agent, có chọn được "RTX PRO 6000" trong notebook không).
- **TabPFN-2.5:** giấy phép phi thương mại yêu cầu người dùng tự chấp nhận — chủ dự án quyết; hiện chỉ dùng TabICL-v2.
- **Chờ quyết định định nghĩa (trước khi chạy thật):** J3.1 "duplicates" là i.i.d. hay không-i.i.d. (như grouped)?
  J2.7 precision "chặt" (block phải nằm trong 1 thành phần thật) hay "theo feature"?
