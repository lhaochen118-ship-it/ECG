# E3b-REAL — kết quả screening (2026-12-15)

**Tổng quan:** 160 unit, 103 chạy, 57 bỏ qua, 0 lỗi; 5 seed mỗi ô. Code khoá ở commit `c4f9094`. Verdict
screening: `{"E3b-01": "SCREEN", "red_flag": false}`.

## 1. An toàn: dương

- **Không có red flag.**
  - 19 unit được chứng nhận, và **0** unit được chứng nhận làm hại T.
  - Ô đã gây red flag ở E3 (bike, n = 2000) nay CRB **bỏ phiếu trắng ở 5/5 seed**, trong khi bản không chứng nhận
    (CRB_uncert) có gain −.637.
  - Khi V cùng giai đoạn với T, chứng nhận chặn được patch có hại. Đây là xác nhận trực tiếp cho chẩn đoán của red flag E3.
- **Bằng chứng giá trị của bước chứng nhận:** house_prices có CRB_uncert −.154 (n = 500) và −.145 (full); CRB_cert
  bỏ phiếu trắng ở cả hai.

## 2. Giá trị thực dụng: âm

Median gain Huber tương đối trên T (5 seed):

| task | n | CRB_cert | CRB_uncert | retrain_HS | retrain_HSV | tuned_HS | cert |
|---|---|---|---|---|---|---|---|
| bike_sharing_dc | 500 | **.545** | .544 | .001 | .072 | .004 | 1.0 |
| bike_sharing_dc | 2000 | 0 | −.637 | −.000 | .196 | .003 | 0 |
| bike_sharing_dc | 5000 | **.743** | .553 | .001 | .372 | .001 | 1.0 |
| wind_ireland | 500 / 2000 / full | 0 / **.159** / **.194** | .095 / .160 / .197 | .053 / .126 / .117 | .087 / .174 / .194 | .046 / .127 / .126 | 0 / 1 / 1 |
| california_housing | 500 / 2000 / 5000 / full | 0 | −.019 … .010 | .022 / .017 / .033 / .024 | .012 … .066 | .009 … .033 | 0 / 0 / 0 / .2 |
| diamonds | 500 / 2000 / 5000 / full | 0 | −.024 … .005 | −.002 … .045 | −.000 … .086 | −.016 … .051 | 0 |
| employee_salaries | 500 / 2000 / full | 0 | −.012 … .026 | .020 / .086 / .073 | .007 / .140 / .184 | .016 / .034 / .086 | 0 |
| house_prices_ames | 500 / full | 0 | −.154 / −.145 | .078 / .114 | .178 / .295 | .087 / .202 | 0 |
| qsar_tid_11 | 500 / 2000 | 0 | −.007 / .048 | .025 / .093 | .077 / .162 | .018 / .078 | 0 |

- CRB_cert chỉ dương ở hai task temporal: bike (n = 500/5000) và wind (n = 2000/full). Ở đó nó **thắng** retrain_HS
  và tuned_HS (cùng số nhãn); với bike, nó thắng cả retrain_HSV.
- Ở 5 task iid/grouped, CRB luôn bỏ phiếu trắng (gain 0), trong khi retrain_HS/tuned_HS đạt +.02…+.20. Ở đây retrain
  vượt CRB.
- **Dự báo gate (size "full"):**
  - median của các median theo task = 0, nên (a) FAIL;
  - 1/5 task dương, nên (b) FAIL;
  - (c) PASS;
  - retrain_HS ≥ CRB ở 4/5 task.
- **Kết luận:** nếu chạy full với cùng code thì E3b-01 gần như chắc chắn FAIL.

## 3. Lỗi thiết kế size "full" (phát hiện ở screening)

- **Lỗi:** ở size "full", n = |S-pool| + |V-pool| và nS = round(n·20/35). Khi tỉ lệ S-pool/V-pool lệch khỏi 20/15 vài
  dòng (do làm tròn split hoặc do số khối thời gian chia đôi không đều), nS vượt S-pool, nên unit bị bỏ với lý do
  "n_update exceeds S or V pool".
- **Ảnh hưởng:** size "full" bị bỏ hoàn toàn ở moneyball, bike và qsar, và ở 2/5 seed của wind.
- **Hệ quả:** gate chỉ tính được trên 5/8 task, nên điều kiện (b) ≥ 6/8 **không thể đạt về mặt cơ học**.
- E3 không có lỗi này vì E3 âm thầm cắt S-pool (`Sp[...][-nS:]`) mà không kiểm. E3b thêm bước kiểm nên lộ ra.
- **Sửa đề xuất** (amendment trước full, cần chủ dự án duyệt): ở size "full", dùng S = toàn bộ S-pool và V = toàn bộ
  V-pool, không làm tròn theo tỉ lệ 20:15.

## 4. Quyết định cần chủ dự án

1. Có sửa lỗi size "full" bằng amendment A1 (trước full, seed full mới) không?
2. Có chạy full không? Theo dự báo ở §2, gate sẽ FAIL. Full chỉ cho CI chặt hơn cho kết luận âm, cùng với kết quả
   dương về an toàn (0 chứng nhận gây hại) và kết quả dương ở hai task temporal.
