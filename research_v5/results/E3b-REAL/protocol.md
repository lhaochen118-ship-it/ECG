# E3b-REAL — giao thức E3 mới: V cùng giai đoạn với T (E3b-01)

Track E, wave W3. Viết ngày 2026-12-15, **sau** red flag ở screening của E3-REAL
(`results/E3-REAL/RED_FLAG_SCREENING.md`) và **trước** mọi lượt chạy E3b. Code:
- `research_v5/experiments/e3b_real.py`; tái dùng `e3_real.py` cho load, to_numeric, fit_es, RestrictedCRB, TUNE_GRID;
- `track_e/frozen_base_crb.py`.

Code chính xác là commit chứa file này. Chỉ dùng task dev, tức 8 task của E3. Không dùng task nào để dành cho xác
nhận (W4).

## Lý do

Ở E3, regime temporal có thứ tự H → S → V → T theo thời gian. Với bike_sharing ở n = 2000: S toàn mùa hè, V toàn mùa
thu, T chủ yếu mùa đông. Patch được chứng nhận đúng trên V nhưng làm hại T (gain −1.54). Chứng nhận chỉ bảo đảm cho
phân phối của V, nên muốn claim cho T thì **V phải cùng phân phối với T**.

E3b thay đổi duy nhất điểm này. Mọi thứ khác giữ như E3.

## Split

**Task temporal** (bike_sharing_dc theo giờ, wind_ireland theo ngày):
- Sắp theo thời gian:
  - H = 50% đầu;
  - S-pool = 20% tiếp theo;
  - giai đoạn triển khai D = 30% cuối.
- D được cắt thành các khối liền nhau: bike 24 giờ (một ngày), wind 7 ngày (một tuần). Mỗi khối được gán ngẫu nhiên
  vào V-pool hoặc T, mỗi bên một nửa số khối.
- Hệ quả: V và T cùng giai đoạn, và hoán đổi được (exchangeable) ở mức khối.
- S = nS dòng gần nhất của S-pool (như E3).
- V = nV dòng lấy từ các khối của V-pool theo thứ tự khối ngẫu nhiên, sau đó trộn ngẫu nhiên từng dòng trước khi đưa
  vào e-process.

**Task iid và grouped:** giống E3. Dùng `split_hsvt` với tỉ lệ .5/.2/.15/.15; với task grouped thì cả nhóm đi vào
cùng một phần.

`n_update` được chia S:V = 20:15 như E3. Nếu nS vượt S-pool hoặc nV vượt V-pool thì unit bị bỏ qua và ghi lý do.

## Arm, metric, tham số (không đổi so với E3)

| Mục | Nội dung |
|---|---|
| Arm | F_frozen (LightGBM fit trên H, early stopping trên 15% nội bộ của H); CRB_cert (FrozenBaseCRB, α = .05, γ = 0, 3 fold, max_steps 32, CONST/LIN/SHAPE/PAIR, SHAPE giới hạn top-20 feature khi d > 20); CRB_uncert; LGB_retrain_HS; LGB_retrain_HSV; LGB_tuned_HS (lưới 6 cấu hình trên H∪S) |
| Metric chính | Gain Huber tương đối trên T so với F_frozen, với δ lấy từ y_S (đúng estimand được chứng nhận) |
| Metric phụ | RMSE, MAE (không chứng nhận) |
| Size | 500, 2000, 5000, "full" (toàn bộ pool S+V) ở cả screening và full |
| Seed | smoke 1 (bike_sharing_dc, n = 500); screening 5; full 10. Seed độc lập với E3: `make_rng(MASTER, 'E', 'E3b-01', seed, level|task|size)` |

## Luật red flag (đăng ký trước, áp dụng ở mọi level)

Một ô (task, size) bị coi là red flag nếu có **ít nhất 3 seed được chứng nhận** và gain T trung vị **trên các seed
được chứng nhận** < −.05.

- Red flag ở screening: **không chạy full**. Ghi kết quả là RED_FLAG và báo chủ dự án.
- Red flag ở full: verdict E3b-01 = RED_FLAG, thay cho PASS/FAIL.
- Luôn báo cáo tổng số unit được chứng nhận và số unit được chứng nhận nhưng gain T < 0.

## Gate (chỉ ở full, size "full")

Gate như E3. Với mỗi task, lấy median theo seed của gain CRB_cert; E3b-01 = PASS nếu cả ba điều kiện đều đúng:
- (a) median của các median theo task > 0;
- (b) ít nhất 6/8 task có median > 0;
- (c) không task nào có median < −5%.

Ngoài gate, báo cáo thêm:
- `practical_advantage = False` nếu LGB_retrain_HS ≥ CRB_cert ở ≥ 6 task, hoặc LGB_tuned_HS ≥ CRB_cert ở ≥ 6 task
  (spec §9);
- tỷ lệ chứng nhận, thời gian, và khoảng bootstrap của trung bình theo task.

## Quy trình

1. `lock('research_v5/results/E3b-REAL', 'E3b')` rồi commit, trước mọi lượt chạy.
2. smoke → screening → kiểm luật red flag → full (chỉ khi không có red flag).
3. `python research_v5/results/E3b-REAL/analysis.py <level>`.

## Giới hạn đã biết (ghi trước)

- Trong một khối, các dòng tương quan với nhau (giờ trong ngày, ngày trong tuần), nên V không iid ở mức dòng mà chỉ
  hoán đổi được ở mức khối. E-process giả định các quan sát V độc lập có điều kiện. Vì vậy tính hợp lệ ở regime này là
  **xấp xỉ**: số mẫu hiệu dụng nhỏ hơn nV. Kết quả temporal được báo riêng.
- Vì V và T trộn lẫn trong cùng giai đoạn, E3b trả lời câu hỏi "cập nhật có cải thiện giai đoạn hiện tại không", **không** phải dự báo tương lai xa hơn T.
- moneyball (1232 dòng) chỉ chạy ở size "full", vì pool S+V khoảng 430 dòng.

## Amendment A1 (2026-12-15, sau screening, TRƯỚC full; chủ dự án duyệt)

**Lỗi phát hiện ở screening** (`SCREENING_RESULT.md` §3): ở size "full", nS = round(n·20/35) có thể vượt S-pool vài
dòng. Unit khi đó bị bỏ qua, nên size "full" mất hẳn ở moneyball, bike và qsar, và mất một phần ở wind. Gate (b)
≥ 6/8 vì vậy không thể đạt về mặt cơ học.

**Sửa:** ở size "full", S = toàn bộ S-pool và V = toàn bộ V-pool (nS = |S-pool|, nV = |V-pool|). Các size 500, 2000
và 5000 giữ nguyên.

**Những gì không đổi:** arm, gate, luật red flag, α, seed full (10 seed, độc lập với screening vì seed phụ thuộc
level) và mọi tham số khác.

Lock được làm lại sau amendment này. Commit trước đó (`c4f9094`) là bản khoá gốc. Kết quả screening vẫn giữ là kết
quả của code gốc.
