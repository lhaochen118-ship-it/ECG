# Kết quả âm — ECG V3 → V4 → V5.1 (2026-12-14)

Nguồn tổng: `research_v5/HANDOFF_V5.md`. Số liệu: `research_v3/jobs/*`, `research_v4/jobs/*`, `research_v5/results/*`.

### V3-A1 — CS trung bình theo participant với envelope biết trước không thêm power so với EB-CS
- **Bằng chứng:** A1 hợp lệ (0 bác bỏ sai/18 ô null) nhưng envelope phóng đại E[U²] 9–32×. **Nguồn:** `research_v3/jobs/A1-PARTICIPANT-CS/`.

### V3-B3 — M1-ms + Huber không thắng Huber boosting trên dữ liệu thật
- **Bằng chứng:** 0/3 bộ thắng; LGB_HUBER mạnh nhất. Cơ chế bền là loss Huber, không phải M1-ms (B2). **Nguồn:** `research_v3/jobs/B3-SEMISYNTH-REAL/`.

### V3-D4 — Memory ARD không chuyển sang task mới
- **Bằng chứng:** 3/8 ô; qsar bị hại 1.08; kém LightGBM +.073 log. **Nguồn:** `research_v3/jobs/D4-ARD-FRESH-DEV/`.

### V3-D3 — Gate "any step = 0/104" quá khắt khe
- **Bằng chứng:** 2/104 (Wilson upper .067) dù cả hai sự kiện có ích; ở 104 unit, Wilson ≤ .05 đòi đúng 0 sự kiện.
- **Hàm ý:** null cần ≥ 400 unit, và định nghĩa null = "gây hại". **Nguồn:** `research_v3/jobs/D3-*`, D-022.

### V4-E1 — Lệch loss: chứng nhận Huber nhưng base và metric là MSE dẫn tới chứng nhận "sai"
- **Bằng chứng:** perm 33/400 có bước, harmful 32/400, chủ yếu ở diamonds n = 2000. Huber trên test giảm 2–7% nhưng MSE tăng 1.7–6.8%.
- **Hàm ý:** loss chứng nhận phải trùng metric; V5 sửa được (E1-06: 1/1000). **Nguồn:** `research_v4/jobs/E1-NULL-CALIBRATION/`.

### V4-E2 — CRB trên LightGBM mạnh gần như không chứng nhận; giữ V riêng gây thiệt hại
- **Bằng chứng:** CRB/base ≈ 1.000; kém LGB_full +.066 log. **Nguồn:** `research_v4/jobs/E2-POSITIVE-CONTROLS/`.

### V5-E2 — Chứng nhận không có power ở n_update ≤ 500; PAIR XOR yếu (E2-04 FAIL)
- **Bằng chứng:**
  - n = 500: chứng nhận 0–7% dù CRB_uncert có gain .07–.13.
  - E2-04 ở n = 2000: 25% chứng nhận, gain trung vị 0.
- **Nguồn:** `research_v5/results/E2-CONTROLS/`.

### V5-P1 — Allocation "bottleneck" không tiết kiệm nhãn so với active round-robin khi H1 đúng
- **Bằng chứng:** tiết kiệm 0–6% so với active RR (so với uniform là 41–72%); chỉ fail-fast ở null mới tiết kiệm (15–29%). **Nguồn:** `research_v5/results/P1-SIM/`.

### V5-S1 — Envelope dưới từng điểm của ratio set gần như không có power với D ±1
- **Bằng chứng:** r2 J4: 46/5000; r5 J4: 17/5000. Chỉ thiết kế nhiễu thấp (amendment A1) mới có power .92–1.0.
- **Hàm ý:** cần envelope theo bin (LP). **Nguồn:** `research_v5/results/S1-SIM/`.

### V5-P2/S2 — Trên dữ liệu thật: 0 chứng nhận (an toàn nhưng không có power)
- **Bằng chứng:**
  - P2: 50/50 ABSTAIN.
  - S2: robust 0/40.
  - Gain thật .3–2% ≪ cận δM. Ngoại lệ: bike, gain +56% nhưng bị chặn bởi nhóm thiếu dữ liệu.
- **Nguồn:** `research_v5/results/P2-REAL/`, `S2-REAL/`.

### Vận hành — hàng đợi RTX Kaggle
- **Bằng chứng:** thời gian chờ chiếm 66.2% tổng thời gian job GPU; J3.3 chờ 97.6%. **Nguồn:** `research_v3/GPU_TIMING_AND_NEXT_DIRECTION.md`.

### V5-E3 — Chứng nhận trên V không bảo vệ được T khi dữ liệu dịch chuyển theo thời gian (red flag)
- **Bằng chứng:** bike_sharing ở n = 2000, chứng nhận 5/5 nhưng gain T −1.54. S = hè, V = thu, T = đông; patch theo
  season ngoại suy sai.
- **Hàm ý:** cần V cùng support với T, hoặc bảo vệ support khi áp patch. E3 dừng ở screening.
- **Nguồn:** `research_v5/results/E3-REAL/RED_FLAG_SCREENING.md`.

### V5-E3b — Trên task iid/grouped thật, CRB luôn bỏ phiếu trắng; retrain cùng số nhãn tốt hơn
- 5 task iid/grouped: CRB_cert = 0 ở mọi ô, trong khi retrain_HS +.02…+.11 và tuned_HS tới +.20. Dự báo gate E3b FAIL.
- Lỗi thiết kế: size "full" bị bỏ do làm tròn nS ở 3/8 task.
- **Nguồn:** `research_v5/results/E3b-REAL/SCREENING_RESULT.md`.

### V5-E3b-full — Gate E3b FAIL: CRB không có lợi thế thực dụng so với retrain trên dữ liệu thật
- Size full: 3/8 task dương; median 0; retrain_HS ≥ CRB ở 6/8. Ở iid/grouped, CRB luôn bỏ phiếu trắng.
- **Nguồn:** `research_v5/results/E3b-REAL/FULL_RESULT.md`.
