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

## Đếm test case (39)
PASS 31 · PARTIAL_PASS 1 (X0-04 novelty) · REPORTED 6 (S1-05, S1-06, P-X3, E1, E2, E3 probe) · NOT_RUN 1 (X4 temporal) · FAIL 0.

## Kết quả chính
- Định lý X1 (LP trên lớp Γ = Γ-expectile) đúng số học (sai số 1.1e-14); e-process expectile phủ ≥ 99.3% mọi ô.
- SABER-X thay Grüss bằng expectile: power trên tilt khai báo 0 → 1.000 (L_w .25) / .989 (L_w .5), 0 FC trong 32 000 rep null.
- Dev thật: SABER-X L_w .25 chứng nhận bike + wind E3b 20/20 (V6: 0/20), 0 hại.
- CMM-betting: 0 hại / 100 unit dev + 0/40 unit xác nhận; E3b lấy 92% gain oracle; xác nhận: superconductivity +2.36
  (50% oracle), physiochemical +.252 (90%).
- Âm: power IID thấp (dev 12/60, xác nhận 14/40 triển khai; cpu_activity, grid_stability 0/10); biến kiểm soát (cv) và
  PrPl-EB kém betting; probe 100 nhãn quá yếu; concept drift .8 → FC 2000/2000 (đúng như N1); novelty chỉ PARTIAL.

Báo cáo từng job: `results/X0-AUDIT..X4-CONFIRM/REPORT.md`. Tổng hợp: `FINAL_REPORT_V7.md`. Chuyển giao: `HANDOFF_V7.md`.
Ý tưởng tiếp: `NEXT_BATCH_IDEAS_V7.md`.
