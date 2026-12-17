# Nhánh V8 — mục lục toàn bộ phiên chat 2026-12-14 → 12-17 (V3 → V4 → V5.1 → V6 → V7 → VECTOR)

Mục đích: một khung chat khác đọc file này trước, rồi mở đúng tài liệu để đánh giá, chọn hướng tiếp, tái lập, kiểm chứng
code và viết paper. Nhánh `V8` = nhánh làm việc `claude/amazing-fermi-6xlnop` tại thời điểm lưu (cộng commit lưu trữ này).
- V3–V5.1 đã merge vào main (PR #1–#8).
- V6, V7 và VECTOR chỉ có trên nhánh, chưa mở PR.

## 1. Bảng kết quả theo phiên bản
| phiên bản | gói | kết quả chính | tài liệu vào |
|---|---|---|---|
| V3 | Research Pivot V3.0 | ARD memory + EGC: an toàn (D3b 0/104 hại) nhưng không chuyển sang task mới (D4 FAIL), kém LightGBM; Huber là cơ chế (B2) | `research_v3/STATUS_V3.md`, `GPU_TIMING_AND_NEXT_DIRECTION.md` |
| V4 | PLAN_V4 (residual chứng nhận trên LightGBM) | E1 FAIL do lệch loss (Huber vs MSE), E2 FAIL (CRB ≈ base) | `research_v4/PLAN_V4.md`, `STATUS_V4.md` |
| V5.1 | CSRA Test Execution | W1/W2 PASS; E2-04 PAIR FAIL; E3 red flag (T ngoài support); E3b FAIL gate (3/8 task dương), an toàn PASS | `research_v5/HANDOFF_V5.md`, `STATUS_V5.md`, `FINAL_REPORT_V5.md` |
| V6 | SABER V6.0 | 56 test: 44 PASS, 1 FAIL (S1-19); W2 và W3 gate FAIL (0/8 task dương) | `research_v6/HANDOFF_V6.md`, `STATUS_V6.md`, `THEOREMS_PROOFS_V6.md` |
| V7 | SABER-X + CMM | 5/5 gate PASS; X5 biến thể (6 STRONG_POS / 4 MIXED / 6 MILD_NEG / 0 FAIL); X6 xác nhận mới 3/3 CONFIRMED | `research_v7/HANDOFF_V7.md`, `STATUS_V7.md`, `RECLASSIFICATION_V7.md`, `PAPER_NOTES_V7.md`, `REPRODUCE_V7.md` |
| **VECTOR W5** (2026-12-17) | đợt ý tưởng tiếp | 7 test: 4 PASS, 2 NEG, 1 REPORTED; T5-EB hợp lệ (tighter 6–10×) nhưng population vẫn chặn (cần ~10⁵ U); φ bin F gấp đôi gain batch trên bike | `research_v7/vector/results/w5/FINDINGS.md` |
| **VECTOR** | VECTOR Execution V7.0 | 68 test: 56 PASS, 3 NEG, 4 report-only, 5 chưa chạy (W4); W2 gate PASS, W3 gate FAIL | `research_v7/vector/STATUS_VECTOR.md` → `HANDOFF_VECTOR.md`, `HYPOTHESES_AND_REASONING_VECTOR.md`, `PAPER_NOTES_VECTOR.md`, `ALL_TESTS_VECTOR.md`, `results/w3_diag/DIAG.md`, `NEXT_BATCH_VECTOR.md`, `claims.json` |

## 2. Lưu trữ hội thoại (đã che bí mật)
`docs/chat_archive/`:
- `SESSION_2026-12-14_V3_V4_V5.md`
- `SESSION_2026-12-15_V6.md`
- `SESSION_2026-12-16_V7.md`
- `SESSION_2026-12-16_VECTOR.md`
- `SESSION_2026-12-16_VECTOR_context_summaries.md` (tóm tắt kỹ thuật tự động lúc hết context)

## 3. Phát hiện xuyên phiên bản (tổng hợp)
1. **An toàn thì làm được, hiệu dụng trên dữ liệu thật thì khó.** Mọi chứng chỉ (EGC, CRB, CSRA, SABER, SABER-X, CMM,
   VECTOR) đều hợp lệ trong phạm vi định lý: hại thực tế ≈ 0. Nhưng trên task IID thật, gain có thể chứng nhận được rất
   nhỏ (≤ .0004 trên thang [0,1]), và retrain không chứng nhận thường thắng nhẹ (V5 E3b, V6 W3, V7 X3, VECTOR W3).
2. **Thứ thực sự tăng power trên dữ liệu thật là chuẩn hoá tầm (range) của thống kê:**
   - V7: kẹp ứng viên về F làm B/sd(D) từ 9–38 → nhỏ, nên CMM triển khai 46 → 84–89/120 (X5) và được xác nhận ở X6.
   - VECTOR: số hạng population dùng range 1 nên chặn mọi triển khai (DIAG).
   - Bài học chung: dùng cận thích nghi phương sai (EB/betting) và kẹp hướng, không dùng Hoeffding theo range.
3. **Shift có cấu trúc thì gộp thông tin (pooling) có lợi rõ rệt:** VECTOR so với SABER trên W2: M2 .708 vs .089, M4 .999 vs 0.
   Benchmark thật hiện tại (bike/wind/IID) không có loại shift đó, nên không thấy lợi.
4. **Temporal:** bike có gain lớn (≈ .01) và mọi phương pháp tốt đều bắt được. Wind có gain nhỏ. Chưa có benchmark drift thật đủ rộng.
5. **Thiếu task mới để xác nhận:** chỉ còn 2 family chưa đụng (44974, 44975); W4 của VECTOR cần ≥ 12.

## 4. Hướng phát triển đề xuất (thứ tự ưu tiên; cập nhật sau W5: xem `research_v7/vector/NEXT_BATCH_VECTOR.md` mục 12–15)
1. **VECTOR-B (batch mode là primary) + EB population bound + σ chứng nhận theo phương sai**
   (`NEXT_BATCH_VECTOR.md` 1–3): đăng ký mới, dev trên W3 (lần 2, ghi rõ), xác nhận trên family mới.
2. **Kết hợp VECTOR với kẹp của CMM** (thứ đã được xác nhận ở V7 X6): mixture trên menu ứng viên đã kẹp, chứng nhận betting
   theo hướng (direction-wise betting CS) thay cho cận cầu Gaussian.
3. **Benchmark có shift cấu trúc thật** (WILDS / chuỗi thời gian nhiều miền), để đúng loại dữ liệu mà VECTOR mạnh.
4. **Lý thuyết:** T12 (tách biệt mẫu căn chỉnh vs không căn chỉnh), T7 hằng số Le Cam. Nếu không chứng minh được thì thu hẹp
   paper về T15 + thực nghiệm.
5. **W4:** chủ dự án cung cấp ≥ 12 family mới, hoặc duyệt định nghĩa W4 thay thế.

## 5. Quy tắc chủ dự án đang hiệu lực (tóm tắt; nguồn CLAUDE.md, OPS_RULES_V6/V7)
- D-021: GPU.
- D-028: chỉ hiện tiến độ %, báo kết quả cuối, tự chủ, ghi ý tưởng vào repo.
- D-033: chỉ gắn FAIL khi rất tiêu cực; FAIL phải rà code; MILD_NEG phải thử biến thể.
- Luôn giảm thời gian chạy mà không đổi kết quả (song song Kaggle CPU, kiểm tương đương).
- Khoá giao thức trước khi đọc kết quả.
- Không commit bí mật.
