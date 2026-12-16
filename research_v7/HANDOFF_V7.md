# HANDOFF_V7 — chuyển giao V7 (SABER-X + CMM), 2026-12-16

Đọc: `STATUS_V7.md` → `FINAL_REPORT_V7.md` → `results/<job>/REPORT.md` → `NEXT_BATCH_IDEAS_V7.md`.

## 1. Cấu trúc
- `common/` core (seed master 71000000), lock, analysis, `xcs.py` (CS expectile, PrPl-EB, t-test).
- `saberx/certificate_x.py` (certify_x, gamma_star), `saberx/cmm.py` (Certified Model Menu).
- `experiments/x0_audit.py … x4_confirmation.py`, runner `python -m research_v7.experiments.run <JOB> <level> [workers]`.
- `data/x4_tasks.py` — loader OpenML sha256 khoá (cache git-ignored, tự tải lại khi thiếu).
- `results/<job>/` protocol.md, analysis.py, LOCK.json, raw/, summary_*.json, verdict_*.json, REPORT.md.
- `tools/audit_v7.py` — kiểm toán đầy đủ (phải 0 FAIL trước khi chuyển giao).

## 2. Kết quả (39 test case): 31 PASS, 1 PARTIAL_PASS, 6 REPORTED, 1 NOT_RUN, 0 FAIL. 5/5 gate PASS.

## 3. Giả thuyết đã kiểm
| ID | Giả thuyết | Kết quả |
|---|---|---|
| P-X1 | SABER-X có power ≥ .5 trên tilt khai báo (V6 = 0) | XÁC NHẬN (1.000/.989) |
| P-X2 | SABER-X L_w .25 chứng nhận ≥ 8/10 ở bike và wind E3b | XÁC NHẬN (10/10, 10/10) |
| P-X3 | CMM tăng triển khai IID có ích | MỘT PHẦN: 12/60 dev, 14/40 xác nhận, 0 hại; vẫn bỏ lỡ phần lớn gain retrain |
| E1 | CS khác (PrPl-EB) mạnh hơn betting | BÁC BỎ |
| E2 | Biến kiểm soát giảm phương sai đáng kể | BÁC BỎ (var ratio ≈ .9–1.0) |
| E3 | Probe 100 nhãn đủ cho regime B | BÁC BỎ (power quá thấp) |

## 4. Suy luận
- Nút thắt V6 là phạt Grüss, không phải CS hay partition: thay bằng expectile là đủ để mở khoá temporal.
- Ở IID, gain thật (retrain_HS) nhỏ so với biên B → CS cần n_V lớn; Bonferroni/K làm nặng thêm. Đây là mục tiêu V8.
- Γ* là thước đo có ý nghĩa: bike (10) bền, wind (1.25–1.5) mong manh — khớp trực giác về mức dịch chuyển.

## 5. Việc tiếp (ưu tiên)
1. J-01 sample-splitting / fixed-sequence CMM để tăng power IID (giữ hợp lệ).
2. J-06 dữ liệu temporal chưa đụng để xác nhận phần temporal (X4 chỉ IID).
3. J-02 báo đường cong gain-vs-Γ; J-03 menu recency nhiều τ; J-04 probe tuần tự; J-05 phát hiện drift với k nhãn.

## 6. Quy tắc
Như CLAUDE.md (D-028): chỉ hiện tiến độ %, báo kết quả cuối; không commit token; khoá protocol trước full; merge main
cần lệnh cho phép chính xác của chủ dự án. Chưa tạo PR cho V7.

## 7. Bài học vận hành / kỹ thuật (từ phiên V7, để lần sau không lặp lại)
- **Lock V7 băm theo glob** `common/*.py`, `saberx/*.py`, `experiments/<module>.py`: thêm file mới vào `common/` hoặc
  `saberx/` làm MỌI lock cũ verify FAIL ("(new)"). Code mới cho job sau → đặt trong `experiments/<module>.py` của job đó
  (như X5) hoặc thư mục mới (`research_v7/data/`). `experiments/run.py` không bị băm (sửa JOBS an toàn).
- Chạy `analysis.py` cần `PYTHONPATH=.` (gọi trực tiếp bằng đường dẫn).
- Thời gian (4 vCPU, 4 worker): X1 full ~6 phút (X1-04: 1 lệnh CS expectile 6 checkpoint ≈ .064 s); X3 full ~45 phút
  (qsar_tid_11 ≈ 20 phút/unit, bike ≈ 11 s, wind ≈ 4 s, moneyball ≈ 1 s); X2 full ~30 phút; X4 full ~5 phút
  (superconductivity 73–85 s/unit). Tất cả chạy cục bộ, không cần Kaggle.
- OpenML: `api.openml.org/data/v1/download/<file_id>` trả 301 (HTML) — dùng parquet
  `https://data.openml.org/datasets/<did//10000:04d>/<did>/dataset_<did>.pq`; sha256 ghi trong `data/x4_tasks.py`.
  grid_stability có cột `stabf` = hàm của target (rò nhãn) → bỏ.
- Seed V7 (`make_rng(…, 71000000)`) khác V6: X2 replay cùng design nhưng khác dữ liệu → S1-19 V6 (2/2000) không tái hiện
  (0/2000). X3 dùng lại key rng V6 nên split/F/plan trùng W3 (so cặp được).
- Runner sắp unit theo cost (LPT): unit nặng chạy trước → thanh tiến độ đứng ở 0% khá lâu, không phải treo.
- Quan sát kỹ thuật quan trọng (động cơ X5): trên task thật B/sd(D) ≈ 20–30 (B = δ·M, M = quantile .995 của |c−F| trên S);
  CS betting chỉ cược tối đa λ = 1 so với B → biên lỏng làm mất power. Siết clip (.95/.90/.75) giảm B mà gần như không mất
  gain (smoke: cpu_activity được triển khai khi clip ≤ .95; wind clip .90 gain 1.79 > oracle .995 1.66).
