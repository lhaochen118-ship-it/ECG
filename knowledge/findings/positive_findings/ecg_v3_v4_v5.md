# Kết quả dương — ECG V3 → V4 → V5.1 (2026-12-14)

Nguồn tổng: `research_v5/HANDOFF_V5.md`.

### V3-D3b — Residual chứng nhận trên memory ARD an toàn và giúp khi có residual
- harmful 0/104 (perm), 0/100 (nores); gain −.089 log so với memory. **Nguồn:** `research_v3/jobs/D3b-ARD-EGC-INTEGRATION/`.

### V5-E1 — e-process mixture-betting với Z bị chặn chứng minh được là hợp lệ
- 7 null × 5000 rep: CP upper .003–.034 ≤ .06. Power ở drift .1 là 66.5%. **Nguồn:** `research_v5/results/E1-DIRECT/`.

### V5-E1-E2E — FrozenBaseCRB (F đóng băng + cross-fit toàn learner + Huber) không chứng nhận sai ở null
- perm 1/1000, oracle 0/1000. Sửa được lỗi lệch loss của V4. **Nguồn:** `research_v5/results/E1-E2E/`.

### V5-E2 — CRB nhặt được cấu trúc base bỏ sót từ n = 2000; harmful 0/4500
- const/linear 96%, sin 78%, offset nhóm 88%.
- Ngoại suy support (E2-08): 100% chứng nhận, gain .63.
- **Nguồn:** `research_v5/results/E2-CONTROLS/`.

### V5-P1 — IUT global + group-conditional hợp lệ
- false-safe tối đa .032 (CP upper); power ≥ .9975. **Nguồn:** `research_v5/results/P1-SIM/`.

### V5-S1 — Ratio set hữu hạn bin phủ w và chặn chứng nhận sai; unweighted sai 96–100% dưới shift
- Coverage ≥ .998.
- Robust false-cert ≤ .004.
- Khi giả định bị vi phạm (S1-08/09): robust sai ≤ 2.5%, trong khi plug-in/oracle sai 86–89%.
- **Nguồn:** `research_v5/results/S1-SIM/`.

### V5-E3b — V cùng giai đoạn với T thì chứng nhận chặn được patch có hại trên dữ liệu thật
- 0/19 chứng nhận gây hại.
- bike n = 2000: bỏ phiếu trắng 5/5 (CRB_uncert −.64). house_prices: bỏ phiếu trắng (CRB_uncert −.15).
- Ở bike/wind (temporal), CRB_cert thắng retrain_HS/tuned_HS cùng số nhãn (+.16…+.74).
- **Nguồn:** `research_v5/results/E3b-REAL/SCREENING_RESULT.md`.

### V5-E3b-full — An toàn trên dữ liệu thật (0/66) và lợi thế ở dịch chuyển theo thời gian
- 66 unit được chứng nhận, 0 gây hại (CP upper .044).
- Task temporal: bike .72 so với retrain .004; wind .19 so với retrain .14.
- **Nguồn:** `research_v5/results/E3b-REAL/FULL_RESULT.md`.
