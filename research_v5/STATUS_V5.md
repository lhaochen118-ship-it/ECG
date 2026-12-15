# V5.1 status (cập nhật 2026-12-14)

Bàn giao đầy đủ (giả thuyết, suy luận, hướng tiếp): `HANDOFF_V5.md`. Trong bảng, **(chạy)** nghĩa là job đang chạy
nền lúc ghi file; xem `results/<JOB>/verdict.json` để có số cuối.

| Wave | Job / test | Verdict | Một dòng |
|---|---|---|---|
| W0 | C0-01..04 | PASS | guard repo, lock, split isolation, tái lập |
| W1 | E0-01..14 | PASS | FrozenBaseCRB đúng (trùng bit, fail-closed, cross-fit) |
| W1 | P0-01..05 | PASS | IUT, luồng tách, allocator dự đoán được (P0-05 có lần đầu FAIL, đã sửa tie-break) |
| W1 | S0-01..07 + SPEC-REF | PASS | CP, ratio set, ngân sách lỗi |
| W2 | E1-01..05, 08, 09 | PASS | null crossing ≤ .034 CP upper (5000 rep mỗi test) |
| W2 | E1-10 | REPORTED | power: drift .05 thì 15.7%, drift .1 thì 66.5% |
| W2 | E1-06, E1-07 | PASS | CRB end-to-end null: 1/1000, 0/1000 |
| W2 | E2 gate | PASS | 3/4 lõi qua, median gain .156; harmful 0/4500 |
| W2 | E2-01, 02, 03, 06, 07 | PASS | n = 2000 moderate: 96/96/78% chứng nhận; E2-06/07 harmful 0/100 (CP upper .0295) |
| W2 | E2-04 | FAIL | PAIR XOR: 25% chứng nhận, gain trung vị 0 ở n = 2000 (78% ở n = 5000) |
| W2 | E2-05, 08, 09 | REPORTED | offset nhóm 88%; ngoại suy 100%, gain .63; SNR thấp 0% |
| W2 | P1-01..09 | PASS (gate) | false-safe ≤ .032, power ≥ .9975; adaptive tiết kiệm so với uniform, không so với active RR |
| W2 | P1-10 | REPORTED | overlap null 43/2000 |
| W2 | S1-01..07, 10 | PASS (gate, amendment A1) | coverage ≥ .998, false-cert robust ≤ .004; unweighted sai 96–100% dưới shift; power robust ≈ 0 với D ±1 |
| W2 | S1-08, 09 | REPORTED | vi phạm giả định: robust sai 2.5% (J2) và .1% (J4); plug-in/oracle sai 86–89% |
| W3 | E3-01 | **STOPPED_AT_SCREENING (red flag)** | bike (temporal) n = 2000: chứng nhận 5/5 nhưng gain T −1.54, vì T nằm ngoài support của S/V. Không chạy full. Xem `results/E3-REAL/RED_FLAG_SCREENING.md` |
| W3 | E3b-01 | **FAIL** (gate full); an toàn PASS | 240 unit, 0 lỗi. Gate: median 0, 3/8 task dương (bike .72, wind .19, qsar .035); retrain ≥ CRB ở 6/8, không có lợi thế thực dụng. An toàn: 66 unit được chứng nhận, 0 gây hại (CP upper .044); bike n = 2000 bỏ phiếu trắng 10/10 (uncert −.68). `results/E3b-REAL/FULL_RESULT.md` |
| W3 | P2-01 | REPORTED (full, không cờ an toàn) | 50/50 ABSTAIN (nhóm < m0 hoặc gain nhỏ so với δM); false-safe 0; gain T global: bike +56%, còn lại +.4…1.2% |
| W3 | S2-01 | REPORTED (full, không cờ an toàn) | robust 0/40 chứng nhận; coverage 20/20; W_max 1.35–5.7; unweighted 2/40 (không gây hại); gain target −1.4…+1.2% |
| W4 | E4-01, P3-01, S3-01 | KHÔNG chạy | cần giao thức xác nhận mới và task chưa đụng; chờ chủ dự án |
