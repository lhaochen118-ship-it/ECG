> **Cập nhật 2026-12-14:** bảng bên dưới là của EGC v2 (12/12). Từ đó đã chạy:
> - research_v3 (`research_v3/STATUS_V3.md`);
> - research_v4 (`research_v4/STATUS_V4.md`);
> - research_v5 / V5.1 CSRA (`research_v5/STATUS_V5.md`, `research_v5/HANDOFF_V5.md`);
> - **research_v6 / V6.0 SABER (2026-12-15): `research_v6/STATUS_V6.md`, `research_v6/HANDOFF_V6.md`. W2, W3 gate FAIL → W4 NOT_RUN.**
>
> - **research_v7 / SABER-X + CMM (2026-12-16): `research_v7/STATUS_V7.md`, `research_v7/HANDOFF_V7.md`. V7: 5/5 gate PASS (X0–X4), 39 test: 31 PASS, 1 PARTIAL, 6 REPORTED, 1 NOT_RUN, 0 FAIL. Sau D-033: X5-VARIANTS (clip/menu clip STRONG_POS) + X6-FRESH xác nhận trên 4 task mới (H6a/b/c CONFIRMED, 0 hại); `research_v7/RECLASSIFICATION_V7.md`.**
>
> - **VECTOR V7.0 (2026-12-16/17, nhánh `V8`): `research_v7/vector/STATUS_VECTOR.md`, `HANDOFF_VECTOR.md`, mục lục toàn phiên `docs/SESSION_INDEX_V8.md`. 68 test: 56 PASS, 3 NEG, 4 report-only, 5 chưa chạy (W4). W3 gate FAIL.**
>
> Quyết định mới: D-022..D-035 trong `state/DECISIONS.md`. Việc tiếp theo: `research_v7/HANDOFF_V7.md` §5 + `research_v7/NEXT_BATCH_IDEAS_V7.md`.

# STATE (cập nhật 2026-12-12 09:20 UTC — mọi job đã xong; loop dừng)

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
| G1d | J2.0 | FAIL | cost 8.3–43.5× (>10 ở 4/7 ô; CPU 8.33/11.7/8.45, RTX 9.05–43.5 > 10 ở 3/4) ✗; diff california 1.3 tuyệt đối (~3e-5 tương đối) ✗ theo luật khoá; 0 bước chứng nhận ở mọi ô → fail_action: nhánh kernel trong J2.1/J3.2 (D-013) |
| — | J2.2 | SUPPORT | không biến thể nào thắng mặc định → defaults giữ nguyên (I6) |
| G3 (phần) | J3.1 | FAIL | duplicates: tỉ lệ hợp nhất sai 0.175 > 0.096 (heavy_tail 0, grouped 0) |
| G3 (phần) | J3.5 | FAIL | độ dốc EGC đổi theo d (0.13, CI 0.08–0.19) — tuy nhỏ hơn memory (0.18) |
| G2 | J2.1 | FAIL | chính = kernel EGC (D-013): kém TFM có ý nghĩa ở 17/20, tốt hơn 0/20; phụ EGC-TFM: kém 9/20, tốt hơn 1/20 |
| G3 | J3.2 | FAIL | holdout: kernel EGC kém TFM 9/10, tốt hơn 0; EGC-TFM kém 8/10 |
| — | J2.4 | NOT_SUPPORTED (H09) | EGC gap OOD nhỏ hơn memory 2/4 (cần ≥3/4); H09 không bị bác bỏ; lesion 3/4 (mọi CI chứa 0) |
| — | J3.4 | INCOMPLETE (40/43 quy được) | kernel: 26/26 MEM-KERNEL (EGC không hại; nút thắt = kernel memory); EGC-TFM phân loại: 14/17 MEM-LOGIT; 3 ca nhỏ chưa quy được — results/J3.4/failures.md |
| — | J2.1c | FAIL (luật) | EGC-TFMc (memory = logit TFM gốc) ≈ TFM: 121/123 unit 0 bước; khác biệt |rel| trung bình theo bộ ≤ 1.3e-7 (trừ credit_card 2.7e-4) nhưng CI hẹp → 'có ý nghĩa' kém 1+3, tốt 3+2 trên chênh lệch cỡ sai số số; không đổi luật |
| — | J2.8x | INFO (H20 thăm dò) | n=50k: EGC-TFM 591 s ✓, kernel EGC 3310 s (119 GB) ✗; n=100k: EGC-TFM quá 1 h ✗, TFM 9 s, HGB 0.3 s |
| — | J2.8 | SUPPORT (H20) | mọi phương pháp xong n=20000 < 30 phút (CPU + RTX) |
| G3 (phần) | J3.3 | FAIL | A: J3.2 72/72, J2.1 70/72 (jm1 n500 s1 nhánh kernel AUC lệch 4.1e-6 (EGC) / 1.6e-5 (EGC-cert) > 1e-6); 8 job có version gap (code đã đổi/chưa commit); B: 21/21 bảng giống hệt. Chạy trên e07 RTX (D-017) |
| G3 | J3.7 | FAIL (0/7) | Mục 29: 0/7 tuyên bố ủng hộ; ngoài mục: H18, H20 ủng hộ — results/J3.7/claims_audit.md |

Tài liệu chuyển giao: `docs/HANDOFF.md`; hướng (b): `docs/DIRECTION_B_STRONGER_MEMORY.md`.

## 3 việc tiếp theo
1. Hết việc theo kế hoạch: G2/G3 FAIL → không công bố (D-014); loop đã dừng.
2. Chủ dự án quyết hướng tiếp: (a) bỏ, (b) nghiên cứu memory mạnh hơn (J3.4: 26/26 lỗi kernel do memory), (c) viết báo cáo âm.
3. Nếu cần J3.3 PASS: sửa `J3_3._cmp/_key`, chạy lại J1.1–J1.4, J1.6, J1.7 (ghim mặc định cũ b883d7921697), J1.5, J2.0, J2.2, J2.3, J2.4, J2.6, J2.7, J3.1, J3.5 trên code đã commit, rồi chạy lại J3.3 (HANDOFF §6, §9).

## Còn mở (sau kiểm toán, xem docs/HANDOFF.md §13)
- Nhánh: làm việc `claude/compassionate-einstein-ll3414`; chuyển giao `claude/egc-stronger-memory`.
- Kernel J3.3 thừa trên e02 (T4) RUNNING lúc dừng loop: không huỷ, không tải; cần kiểm/dọn.
- `tests/test_invariants.py` (§19.4) chưa viết; invariant 2, 3, 4, 6 chưa có test.
- Câu hỏi chưa trả lời (3 câu này nay đã lỗi thời — xem HANDOFF §9b): kịch bản C (thu gọn J2.1); G1d ngưỡng tuyệt đối/tương đối; chấp nhận EGC-TFM làm phép so sánh chính?
- TabPFN-2.5 giấy phép (đã đọc): chỉ phi thương mại, đầu ra cũng phi thương mại, không cho người tiêu dùng (BGB §13), trọng số có thể khoá HF.

## Blocker
- **RTX PRO 6000:** e01, e02 xin RTX nhưng nhận máy CPU (`ECG_NO_GPU`, image `kaggle-images/python`, QL-A51);
  [LỖI THỜI 12-12: e01/e02 nay là tài khoản T4; J3.3 bỏ ghim e03 (254628e) và chạy đua e02/e04–e07 (D-017)]
  e02 TIER-COOL; **e03 CÓ RTX PRO 6000 (Blackwell 95 GB, 48 CPU)** — mọi job GPU ghim e03. Cần chủ tài khoản kiểm tra trong giao diện Kaggle (verify điện thoại, accept
  luật cuộc thi generalist-gaming-agent, có chọn được "RTX PRO 6000" trong notebook không).
- **TabPFN-2.5:** giấy phép phi thương mại yêu cầu người dùng tự chấp nhận — chủ dự án quyết; hiện chỉ dùng TabICL-v2.
- **Chờ quyết định định nghĩa (trước khi chạy thật):** J3.1 "duplicates" là i.i.d. hay không-i.i.d. (như grouped)?
  J2.7 precision "chặt" (block phải nằm trong 1 thành phần thật) hay "theo feature"?
- **G1d ngưỡng 1e-4:** code reduce (khoá) so sai số tuyệt đối; với mục tiêu thang 1e5 (california) float32 cho ~1
  tuyệt đối (~6e-6 tương đối). Không đổi luật sau khi thấy số; báo chủ dự án quyết. J2.1 chạy đầu cơ (spec) trên
  TFM; nếu chủ dự án giữ luật tuyệt đối → G1d FAIL → fail_action (bộ nhớ kernel trong J2.1, thu hẹp tuyên bố).
  [ĐÃ GIẢI QUYẾT bởi D-013: vế chi phí FAIL dù dùng ngưỡng nào ⇒ G1d FAIL.]
- **Lịch tự động:** tác vụ theo giờ "ECG auto-resume hourly" TẮT (không xoá) 09:17 ngày 12-12; loop đã dừng.
