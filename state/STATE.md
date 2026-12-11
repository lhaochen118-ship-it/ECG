# STATE (cập nhật 2026-12-11 17:10 UTC — kế hoạch 7 h: docs/PLAN_7H.md)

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
| G1d | J2.0 | FAIL | RTX: cost 8.3–43.5× (>10 ở 5/7 ô) ✗; diff california 1.3 tuyệt đối (~3e-5 tương đối) ✗ theo luật khoá; 0 bước chứng nhận ở mọi ô → fail_action: nhánh kernel trong J2.1/J3.2 (D-013) |
| — | J2.2 | SUPPORT | không biến thể nào thắng mặc định → defaults giữ nguyên (I6) |
| G3 (phần) | J3.1 | FAIL | duplicates: tỉ lệ hợp nhất sai 0.175 > 0.096 (heavy_tail 0, grouped 0) |
| G3 (phần) | J3.5 | FAIL | độ dốc EGC đổi theo d (0.13, CI 0.08–0.19) — tuy nhỏ hơn memory (0.18) |
| G2 / G3 | J2.1 / J3.2 | đang chạy | nhánh TFM trên RTX e03 + nhánh kernel (J2.1k/J3.2k) trên CPU; phương pháp chính chọn theo luật D-013 |
| — | J2.4 / J2.8 | giao thức khoá (88128bb) | J2.4 chạy cục bộ; J2.8cpu trên e02, J2.8gpu trên e03 sau G2/G3 |

## 3 việc tiếp theo
1. Merge J2.4 (cục bộ), J2.8, J2.1 (+k), J3.2 (+k) khi xong (`python ops/merge.py <job>`).
2. Sau G2/G3: J3.3 (tái lập), J3.4 (phân tích lỗi), J3.7 (audit tuyên bố/báo cáo), `tests/test_invariants.py`.
3. (17:13 UTC: chủ dự án đồng ý thủ tục, CHƯA ghi proceed → kernel EGC là chính theo D-013; chạy xong hết thì tự dừng.) Chủ dự án quyết G1d (ghi `{"J2.0": {"proceed": true}}` vào state/gate_decisions.json nếu chấp nhận EGC-TFM) TRƯỚC khi đọc J2.1/J3.2.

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
