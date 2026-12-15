# E3b-REAL — kết quả full (2026-12-15): **E3b-01 FAIL** (gate đăng ký trước); an toàn PASS

**Tổng quan:**
- 320 unit: 240 chạy, 80 bỏ qua (n_update lớn hơn pool, đúng luật), 0 lỗi. 10 seed mỗi ô.
- Code khoá ở commit `1c46246` (amendment A1, size "full" = toàn bộ pool). Wall 885 s với 4 worker.

## Gate (size "full", 8/8 task)

| Điều kiện | Kết quả |
|---|---|
| (a) median của các median theo task > 0 | **0.0 → FAIL** |
| (b) ≥ 6/8 task dương | **3/8 → FAIL** (bike .717, wind .190, qsar .035) |
| (c) không task nào < −5% | PASS (min 0) |
| Trung bình các median theo task, bootstrap 95% | .118 [.004, .297] |
| retrain_HS ≥ CRB_cert | 6/8 task |
| tuned_HS ≥ CRB_cert | 6/8 task |
| practical_advantage | **False** |

## An toàn: PASS

- Không có red flag.
- **66 unit được chứng nhận, 0 unit gây hại trên T** (CP upper một phía .044).
- **bike n = 2000:** CRB_cert bỏ phiếu trắng 10/10 seed, trong khi CRB_uncert = −.68. Đây là ô từng gây red flag ở E3.
- **CRB_uncert âm, CRB_cert = 0:** house_prices (−.11), moneyball (−.09), diamonds n = 500 (−.09). Bước chứng nhận
  làm đúng vai trò "không làm hại".

## Giá trị thực dụng: âm, trừ hai task temporal

| task | size full: CRB_cert | retrain_HS | tuned_HS | retrain_HSV | cert |
|---|---|---|---|---|---|
| bike_sharing_dc | **.717** | .004 | .010 | .413 | 1.0 |
| wind_ireland | **.190** | .142 | .144 | .211 | 1.0 |
| qsar_tid_11 | .035 | .103 | .120 | .149 | .7 |
| california_housing | 0 | .056 | .047 | .085 | 0 |
| diamonds | 0 | .043 | .030 | .058 | .3 |
| employee_salaries | 0 | .165 | .146 | .198 | 0 |
| house_prices_ames | 0 | .039 | .025 | .073 | 0 |
| moneyball | 0 | .051 | .051 | .079 | 0 |

- **Task temporal:** CRB_cert thắng rõ retrain và tuned với cùng số nhãn. Với bike, nó thắng cả retrain_HSV (dùng thêm
  nhãn V). Cách giải thích: F fit trên dữ liệu cũ bị lệch mức. Patch CONST/SHAPE chỉnh lại mức chỉ cần vài nghìn nhãn,
  còn retrain trên H∪S vẫn bị dữ liệu cũ (H, chiếm đa số) kéo lại.
- **Task iid/grouped:** CRB gần như luôn bỏ phiếu trắng. Retrain cùng nhãn đạt +4…+17%. Một base LightGBM mạnh trên
  dữ liệu iid để lại residual quá nhỏ so với cận chứng nhận δM, nên chứng nhận không đủ power. Điều này lặp lại kết quả
  V4-E2.

## Kết luận

- Claim "CRB là lớp cập nhật tổng quát tốt hơn retrain" **bị bác bỏ** (gate FAIL, không có lợi thế thực dụng).
- Claim hẹp được ủng hộ trên dev:
  - **"chứng nhận không làm hại"**: 0/66;
  - **"thắng retrain khi base lệch theo thời gian và V cùng giai đoạn với T"**: 2/2 task temporal.
- Claim hẹp này cần được xác nhận trên task mới (W4), với giao thức đăng ký trước.
