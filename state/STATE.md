# STATE (cập nhật 2026-12-11 16:55 UTC — kế hoạch 7 h: docs/PLAN_7H.md)

## Gate / kết quả
| Gate | Job | Kết quả | Ghi chú |
|---|---|---|---|
| G0 | J1.1 | PASS | mọi null ≤ α+3SE; power 0.9945 |
| G1a | J1.2 | PASS | 0/600 hợp nhất sai; chạy lại với mặc định D-004: vẫn PASS (results/confirm/J1.2_D004) |
| G1b | J1.3 | FAIL | bước chứng nhận σ 0.5/1/4 = 14.4/17.6/0 (không đơn điệu) → bỏ khung Go-CLS, huỷ J3.6 (D-006) |
| — | J1.4 | NOT_SUPPORTED | novelty gate không giúp ngoại suy → mặc định novelty_gate=false (D-004) |
| — | J1.6 | MIXED | giữ β=0.5 (D-005) |
| — | J1.7 | SUPPORT | tổn hại lesion giảm theo k ở σ thấp |
| G1c | J1.5 | FAIL (chỉ vế HGB) | không tệ hơn memory 6/6 (H04 giữ); ≤1.1×HGB chỉ 3/6 → theo fail_action vẫn chạy J2.0… (D-009) |
| — | J2.6 | SUPPORT (H18) | phân loại: không tệ hơn memory 6/6; tốt hơn rõ ở banknote, spambase (D-010) |
| — | J2.7 | FAIL | precision thành phần < 0.7 (luật chặt) |
| — | J2.3 | FAIL | SYN-MIX: gain cực đại ở n=1000 ✓; SYN-ADD: gain tăng đến n=5000 (không cực đại giữa) ✗; EGC dốc hơn memory ở cả hai ✓ |
| G1d | J2.0 | GPU đang chờ (e03) | CPU n≤3000: cost 8.3–8.5× (≤10 ✓); california sai số tuyệt đối 1.3 (tương đối 6e-6) > 1e-4 tuyệt đối → vấn đề đơn vị ngưỡng, chờ chủ dự án |
| G2 / G3 | J2.1 / J3.2 | giao thức khoá (D-011, D-012) | chạy trên RTX e03 sau J2.2; J3.2 song song (spec) |

## 3 việc tiếp theo
1. J2.0 GPU → G1d (+ đo chi phí GPU để chia lại shard J2.1/J3.2).
2. J2.2 xong → defaults (I6) → J2.1 + J3.2 tự chạy trên e03.
3. J2.4/J2.8 (agent phụ đang viết), J3.1/J3.5 đang chạy; sau đó J3.3/J3.4/J3.7.

## Blocker
- **RTX PRO 6000:** e01, e02 xin RTX nhưng nhận máy CPU (`ECG_NO_GPU`, image `kaggle-images/python`, QL-A51);
  e02 TIER-COOL; **e03 CÓ RTX PRO 6000 (Blackwell 95 GB, 48 CPU)** — mọi job GPU ghim e03. Cần chủ tài khoản kiểm tra trong giao diện Kaggle (verify điện thoại, accept
  luật cuộc thi generalist-gaming-agent, có chọn được "RTX PRO 6000" trong notebook không).
- **TabPFN-2.5:** giấy phép phi thương mại yêu cầu người dùng tự chấp nhận — chủ dự án quyết; hiện chỉ dùng TabICL-v2.
- **Chờ quyết định định nghĩa (trước khi chạy thật):** J3.1 "duplicates" là i.i.d. hay không-i.i.d. (như grouped)?
  J2.7 precision "chặt" (block phải nằm trong 1 thành phần thật) hay "theo feature"?
- **G1d ngưỡng 1e-4:** code reduce (khoá) so sai số tuyệt đối; với mục tiêu thang 1e5 (california) float32 cho ~1
  tuyệt đối (~6e-6 tương đối). Không đổi luật sau khi thấy số; báo chủ dự án quyết. J2.1 chạy đầu cơ (spec) trên
  TFM; nếu chủ dự án giữ luật tuyệt đối → G1d FAIL → fail_action (bộ nhớ kernel trong J2.1, thu hẹp tuyên bố).
