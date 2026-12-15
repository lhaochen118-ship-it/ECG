# V4.0 status (2026-12-14)
| job | trạng thái | ghi chú |
|---|---|---|
| V4-R0-PRIOR | PASS | novelty thấp–vừa; ứng viên: E (chứng nhận anytime-valid trên base hộp đen; ScoreStop là prior art gần nhất, tiệm cận) và F2 (audit + e-BH); amendments A1–A3 |
| V4-R0-DATA | PASS | confirm regression: mercedes_benz, allstate_claims, superconductivity, physiochemical_protein (+ backup grid_stability, cpu_activity); F4 dev: mammography, give_me_some_credit, airline_satisfaction, higgs; F4 confirm: internet_ads, kddcup09_appetency |
| E0-CORRECTNESS | PASS | crb.py + 7 test pass; ecl không đổi; runtime 12–33× LGB_full → amendment A4 |
| E1-NULL-CALIBRATION | FAIL | perm any-step 33/400, harmful 32/400 (gần hết ở diamonds n=2000); nguyên nhân: chứng nhận loss Huber nhưng base và metric là MSE; teach harmful 0/208 |
| E2-POSITIVE-CONTROLS | FAIL | CRB gần như không chứng nhận (CRB/base ≈ 1.000 ở n=2000); giữ V làm CRB kém LGB_full +.066 log |
| E3–E4 | dừng | theo gate E2 (cần chủ dự án quyết định: E1b/E2b với loss bình phương, hoặc chuyển F1/F2) |
| F1–F6 | chờ | — |

**Tiếp theo (2026-12-14):** chủ dự án chọn "E1b gộp F1" và gửi gói V5.1 CSRA. Phần thay thế cho E1b/E2b/F1 nằm ở
`research_v5/` (xem `research_v5/HANDOFF_V5.md`):
- E1 (null) PASS, vì không còn lệch loss;
- E2 gate PASS ở n = 2000, riêng E2-04 PAIR FAIL;
- E3 trên dữ liệu thật: xem `research_v5/STATUS_V5.md`.

Các idea F2–F6 của PLAN_V4 chưa chạy.
