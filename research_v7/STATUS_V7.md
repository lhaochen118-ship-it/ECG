# STATUS_V7 — SABER-X + CMM (2026-12-16) — HOÀN TẤT

Kế hoạch: `research_v6/RESEARCH_DIRECTIONS_V7.md`. Quyết định: D-031 (bắt đầu), D-032 (amendment X3-A1).
Mọi protocol + analysis khoá (`results/<job>/LOCK.json`) trước khi chạy full; raw ở `results/<job>/raw/full/`.

## Gate
| Job | Gate | Kết quả |
|---|---|---|
| X0-AUDIT | GATE_X0 | PASS (3 PASS + X0-04 PARTIAL_PASS) |
| X1-CORRECTNESS | GATE_X1 | PASS (11/11) |
| X2-SYNTH | GATE_X2 | PASS (11 PASS, 2 REPORTED) |
| X3-DEV | GATE_X3 | PASS (4 PASS, 4 REPORTED) |
| X4-CONFIRM | GATE_X4 | PASS (C1, C2 PASS; temporal NOT_RUN) |
| X5-VARIANTS (D-033, khám phá) | – | 6 STRONG_POS, 4 MIXED, 6 MILD_NEG, 0 FAIL; coverage PASS; sanity == X3 PASS |
| X6-FRESH (xác nhận mới) | H6a/H6b/H6c | 3/3 CONFIRMED (4 STRONG_POS, 3 POS, 5 MILD_NEG, 0 FAIL) |

## Đếm test case (39)
PASS 31 · PARTIAL_PASS 1 (X0-04 novelty) · REPORTED 6 (S1-05, S1-06, P-X3, E1, E2, E3 probe) · NOT_RUN 1 (X4 temporal) · FAIL 0.

## Kết quả chính
- Định lý X1 (LP trên lớp Γ = Γ-expectile) đúng số học (sai số 1.1e-14); e-process expectile phủ ≥ 99.3% mọi ô.
- SABER-X thay Grüss bằng expectile: power trên tilt khai báo 0 → 1.000 (L_w .25) / .989 (L_w .5), 0 FC trong 32 000 rep null.
- Dev thật: SABER-X L_w .25 chứng nhận bike + wind E3b 20/20 (V6: 0/20), 0 hại.
- CMM-betting: 0 hại / 100 unit dev + 0/40 unit xác nhận; E3b lấy 92% gain oracle; xác nhận: superconductivity +2.36
  (50% oracle), physiochemical +.252 (90%).
- Âm: power IID thấp (dev 12/60, xác nhận 14/40 triển khai; cpu_activity, grid_stability 0/10) — **đã sửa bằng clip chặt ở X5/X6, xem cuối file**; biến kiểm soát (cv) và
  PrPl-EB kém betting; probe 100 nhãn quá yếu; concept drift .8 → FC 2000/2000 (đúng như N1); novelty chỉ PARTIAL.

Báo cáo từng job: `results/X0-AUDIT..X4-CONFIRM/REPORT.md`. Tổng hợp: `FINAL_REPORT_V7.md`. Chuyển giao: `HANDOFF_V7.md`.
Ý tưởng tiếp: `NEXT_BATCH_IDEAS_V7.md`.

## Sau D-033 (hạ ngưỡng FAIL; hướng âm nhẹ → biến thể) — X5 + X6
- **X5-VARIANTS** (155 unit: 100 dev + 40 X4 lần 2 + 15 ô coverage): clip chặt ứng viên về F (.75/.90/.95) và menu
  nhiều mức clip sửa điểm yếu power IID: vùng A triển khai 46 → 84–89 /120, captured .34 → .62–.64, hại 0–1/120
  (1 hại = −0.5% oracle). Nguyên nhân gốc (rà code, không có bug): B/sd(D) = 9–38 → CS lãng phí power.
  fh_eb, cv_alloc, cv_beta.5, fixseq_betting, fixseq_fh_eb, split_betting = MILD_NEG; probe 300/1000 = MIXED.
- **X6-FRESH** (40 unit, 4 task CTR23 chưa đụng, khoá trước): menu_clips 28/40 (.653), clip90 25/40, fixseq_clip90 27/40,
  clip75 30/40 (.687) vs base 19/40 (.451); 0 hại ở mọi selector. naval (B/sd 71.5): base 0/10 → clip75 10/10.
  pumadyn32nh: 0 triển khai cho mọi selector (gain/SE ≈ 1.8, giới hạn dữ liệu).
- Đếm tổng V7 sau bổ sung: 39 test gốc + X5 (16 biến thể + 3 kiểm) + X6 (12 biến thể + 3 giả thuyết + units).
  Không có FAIL mới. Phân loại lại toàn bộ V4–V7: `RECLASSIFICATION_V7.md`. Báo cáo: `results/X5-VARIANTS/REPORT.md`,
  `results/X6-FRESH/REPORT.md`.
