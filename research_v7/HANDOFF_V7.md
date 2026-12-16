# HANDOFF_V7 — chuyển giao V7 (SABER-X + CMM), 2026-12-16

Đọc: `STATUS_V7.md` → `FINAL_REPORT_V7.md` → `results/<job>/REPORT.md` → `RECLASSIFICATION_V7.md` → `NEXT_BATCH_IDEAS_V7.md`.
Tái lập / kiểm code: `REPRODUCE_V7.md` (+ `tools/repro_check_v7.py`, `tools/audit_v7.py`). Viết paper: `PAPER_NOTES_V7.md`
(claim ↔ định lý ↔ code ↔ bằng chứng).

## 1. Cấu trúc
- `common/` core (seed master 71000000), lock, analysis, `xcs.py` (CS expectile, PrPl-EB, t-test).
- `saberx/certificate_x.py` (certify_x, gamma_star), `saberx/cmm.py` (Certified Model Menu).
- `experiments/x0_audit.py … x4_confirmation.py`, runner `python -m research_v7.experiments.run <JOB> <level> [workers]`.
- `data/x4_tasks.py` — loader OpenML sha256 khoá (cache git-ignored, tự tải lại khi thiếu).
- `results/<job>/` protocol.md, analysis.py, LOCK.json, raw/, summary_*.json, verdict_*.json, REPORT.md.
- `tools/audit_v7.py` — kiểm toán đầy đủ (phải 0 FAIL trước khi chuyển giao); `tools/repro_check_v7.py` — chạy lại mẫu unit, so bit với raw.
- `experiments/x5_variants.py`, `experiments/x6_fresh.py` — biến thể D-033 và xác nhận mới.

## 2. Kết quả (39 test case): 31 PASS, 1 PARTIAL_PASS, 6 REPORTED, 1 NOT_RUN, 0 FAIL. 5/5 gate PASS.

## 3. Giả thuyết đã kiểm
| ID | Giả thuyết | Kết quả |
|---|---|---|
| P-X1 | SABER-X có power ≥ .5 trên tilt khai báo (V6 = 0) | XÁC NHẬN (1.000/.989) |
| P-X2 | SABER-X L_w .25 chứng nhận ≥ 8/10 ở bike và wind E3b | XÁC NHẬN (10/10, 10/10) |
| P-X3 | CMM tăng triển khai IID có ích | MỘT PHẦN: 12/60 dev, 14/40 xác nhận, 0 hại; vẫn bỏ lỡ phần lớn gain retrain → **sau X5/X6: menu_clips sửa được (§8)** |
| E1 | CS khác (PrPl-EB) mạnh hơn betting | BÁC BỎ (biến thể fh_eb ở X5/X6 vẫn MILD_NEG) |
| E2 | Biến kiểm soát giảm phương sai đáng kể | BÁC BỎ (var ratio ≈ .9–1.0; biến thể cv_alloc/cv_beta.5 MILD_NEG) |
| E3 | Probe 100 nhãn đủ cho regime B | BÁC BỎ (power quá thấp); probe 300/1000 ở X5: MIXED |

## 4. Suy luận
- Nút thắt V6 là phạt Grüss, không phải CS hay partition: thay bằng expectile là đủ để mở khoá temporal.
- Ở IID, gain thật (retrain_HS) nhỏ so với biên B → CS cần n_V lớn; Bonferroni/K làm nặng thêm. Đây là mục tiêu V8.
- Γ* là thước đo có ý nghĩa: bike (10) bền, wind (1.25–1.5) mong manh — khớp trực giác về mức dịch chuyển.

## 5. Việc tiếp (ưu tiên) — BẢN GỐC trước X5/X6; bản cập nhật ở §8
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
- Quan sát kỹ thuật quan trọng (động cơ X5): trên task thật B/sd(D) ≈ 20–30 (smoke; đo đầy đủ ở X5/X6: 8–72) (B = δ·M, M = quantile .995 của |c−F| trên S);
  CS betting chỉ cược tối đa λ = 1 so với B → biên lỏng làm mất power. Siết clip (.95/.90/.75) giảm B mà gần như không mất
  gain (smoke: cpu_activity được triển khai khi clip ≤ .95; wind clip .90 gain 1.79 > oracle .995 1.66).

## 8. Sau D-033 (X5-VARIANTS, X6-FRESH, phân loại lại)
- Kết quả: X5 6 STRONG_POS / 4 MIXED / 6 MILD_NEG / 0 FAIL; X6 H6a/b/c CONFIRMED (0 hại / 40 unit, task mới).
- Giả thuyết đã kiểm thêm: "power IID thấp do B lỏng" — XÁC NHẬN (X5 + X6); "do Bonferroni/K" — BÁC BỎ phần lớn
  (menu 4K vẫn mạnh); "fixed-sequence/split tăng power" — chỉ khi thứ tự đúng / mất nửa V; "probe lớn cứu regime B" —
  chưa kiểm được (benchmark không có drift loại B thật).
- Việc tiếp (ưu tiên): J-07 menu clip mịn / clip theo B/sd; J-08 fixed-sequence thứ tự từ S; J-09 EB/cv trên menu
  clip; J-10 benchmark concept drift thật + probe tuần tự; J-06 xác nhận temporal mới; J-11 chấm lại FAIL V1–V5;
  J-12 clip theo vùng.
- Code mới: `experiments/x5_variants.py` (mọi CS/selector mới, coverage), `experiments/x6_fresh.py` (loader 4 task mới,
  sha256 + cột bỏ đăng ký trước). run.py JOBS có X5-VARIANTS, X6-FRESH. Thời gian: X5 ≈ 1 h, X6 ≈ 5 phút (4 CPU).
- OpenML CTR23 còn chưa đụng (cho xác nhận sau): video_transcoding 44974, wave_energy 44975 (chỉ có trong
  `research_v4/jobs/V4-R0-DATA/ctr23_metadata.json`).
