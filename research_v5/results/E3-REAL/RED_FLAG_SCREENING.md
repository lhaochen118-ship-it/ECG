# E3-REAL — screening red flag: dừng trước full (2026-12-15)

**Quyết định:** theo spec §8, khi screening có red flag thì debug theo giao thức mới, không chạy full. Lượt full đã
tự khởi động sau screening và bị dừng sau 28 unit. Dữ liệu được giữ nguyên ở `raw/full_ABORTED_screening_redflag/`;
nó không được phân tích và không dùng để ra verdict. Verdict của E3-01 là **STOPPED_AT_SCREENING (red flag)**, không
phải PASS hay FAIL.

## Red flag

bike_sharing_dc (regime temporal), n_update = 2000: CRB **chứng nhận 5/5 seed** nhưng gain Huber tương đối trên T
là **−1.39 … −1.59**. RMSE tăng từ khoảng 126 lên khoảng 200. CRB_uncert cũng hại tương tự. Ở n = 500 và n = 5000,
cùng task này cho gain +.47…+.71.

## Chẩn đoán (sau khi có kết quả, không đổi verdict)

Split temporal là H → S-pool → V-pool → T theo thời gian; S và V là các dòng gần T nhất trong từng pool.

| n_update | S (mùa) | V (mùa) | T (mùa) |
|---|---|---|---|
| 500 | hè | thu | đông 2098, xuân 262, thu 247 |
| 2000 | hè (1143) | thu (857) | như trên |
| 5000 | hè 1608, xuân 1249 | thu 2009, hè 134 | như trên |

- Mức y trung bình: H 144, S 216–276, V 281–292, T 236.
- Bộ dữ liệu không có cột năm (loader bỏ đi), nên F, fit trên H (khoảng 2011), đoán thấp cho năm 2012. Patch học "tăng
  mức theo season/month".
- Ở n = 2000, patch học trên S chỉ có mùa hè, được chứng nhận đúng trên V chỉ có mùa thu, rồi áp lên T chủ yếu là mùa
  đông. **Mùa đông không có trong cả S lẫn V**, nên phần SHAPE theo season/month ngoại suy sai.
- Chứng nhận chỉ bảo đảm cho phân phối V. Ở regime temporal, T không cùng phân phối (non-exchangeable) với V, nên
  giả định của định lý bị vi phạm.
- Đây **không** phải lỗi hợp lệ của e-process (E1/E2 đều PASS). Nhưng đây là **giới hạn thực dụng nghiêm trọng**:
  "chứng nhận an toàn" không chuyển qua được sự dịch chuyển theo thời gian.

## Bảng screening (median theo 5 seed; gain Huber tương đối trên T so với F; cert = tỷ lệ chứng nhận)

| task | n | CRB_cert | CRB_uncert | retrain_HS | retrain_HSV | tuned_HS | cert |
|---|---|---|---|---|---|---|---|
| bike_sharing_dc | 500 | .522 | .522 | .010 | .084 | −.009 | 1.0 |
| bike_sharing_dc | 2000 | **−1.536** | −1.391 | .001 | .117 | −.008 | 1.0 |
| bike_sharing_dc | 5000 | .676 | .558 | −.024 | .087 | −.018 | 1.0 |
| california_housing | 500/2000/5000 | 0/0/0 | −.033/−.009/−.003 | −.008/−.000/.032 | .006/.024/.057 | .004/−.002/.024 | 0/0/.2 |
| diamonds | 500/2000/5000 | 0/0/0 | −.018/−.005/−.006 | .013/.009/.029 | .003/−.001/.031 | −.007/−.005/.022 | 0 |
| employee_salaries | 500/2000 | 0/0 | −.012/.003 | .017/.148 | .041/.164 | .064/.104 | 0 |
| house_prices_ames | 500 | 0 | −.033 | .024 | −.052 | .083 | 0 |
| qsar_tid_11 | 500/2000 | 0/.039 | −.034/.042 | .034/.096 | .025/.173 | .044/.088 | 0/.6 |
| wind_ireland | 500/2000 | 0/.164 | .088/.156 | .057/.098 | .069/.149 | .032/.122 | .2/1.0 |
| moneyball | – | bỏ qua: n_update vượt pool S+V | | | | | |

Các ô bị bỏ qua (n_update lớn hơn pool): employee 5000, house 2000/5000, moneyball mọi n, qsar 5000, wind 5000.
Không có unit lỗi.

## Kết luận về giá trị thực dụng (screening)

- CRB_cert dương chỉ ở bike (n = 500/5000), wind (n = 2000) và qsar (n = 2000). Ở các task còn lại, chứng nhận
  abstain, nên gain = 0.
- **LGB_retrain_HSV** (dùng cùng nhãn S+V để fit lại) thường tốt hơn CRB_cert, trừ bike và wind ở n = 2000. Theo spec
  §9, đây không phải thắng lợi thực dụng mạnh.
- CRB_uncert thường âm nhẹ. Chứng nhận vẫn có giá trị là "abstain thay vì làm hại" ở regime iid và grouped.

## Giao thức mới cần chủ dự án quyết định (chưa chạy)

1. Tách regime temporal: yêu cầu V lấy cùng giai đoạn với T (hoặc V là khối ngay trước T, có cùng tập season), hoặc
   báo cáo temporal riêng như "stress test ngoài giả định".
2. Hoặc thêm lớp bảo vệ support: chỉ áp patch trong vùng covariate có mặt ở V; ngoài vùng đó trả về F (abstain cục bộ).
3. Chạy lại E3 dưới protocol mới với seed mới, khoá trước. Bỏ qua moneyball hoặc giảm size cho task nhỏ.
