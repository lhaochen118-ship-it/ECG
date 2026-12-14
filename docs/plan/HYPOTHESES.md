# HYPOTHESES — EGC (Evidence-Gated Consolidation) v2.0 — engine chứng nhận ECL

Mỗi giả thuyết có tiêu chí ủng hộ/bác bỏ đặt trước. 'Bằng chứng sơ bộ' đến từ prototype (1–3 seed, tổng hợp) — KHÔNG phải kết quả công bố.

## H01 (theory-check) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

E-process mixture-betting giữ sai số loại I anytime ≤ α dưới null xấu nhất (E[Z]=0, Z ≥ −1).

- **Ủng hộ nếu:** Tỉ lệ bác bỏ ≤ α + 3·SE trên mọi bộ sinh null.
- **Bác bỏ nếu:** Bất kỳ bộ sinh nào vượt.
- **Học được gì dù kết quả thế nào:** Lỗi cài đặt nếu bác bỏ.
- **Job kiểm chứng:** J1.1
- **Bằng chứng hiện có:** V1 tests: 0.024 / 0.011 / 0.000 / 0.016 tại α=0.05; power 0.994.

## H02 (theory-check) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Đầu-cuối: tỉ lệ lần chạy EGC có ≥ 1 đoạn hợp nhất được chứng nhận nhưng không giảm risk hệ kép (đo trên N_pop) ≤ α.

- **Ủng hộ nếu:** ≤ α + 3·SE trên ≥ 200 lần chạy null.
- **Bác bỏ nếu:** > α + 3·SE.
- **Học được gì dù kết quả thế nào:** Rò rỉ S→V hoặc H0 sai cho hệ kép.
- **Job kiểm chứng:** J1.2, J3.1
- **Bằng chứng hiện có:** Smoke E3: 0/30 null (n=500) dù đường đi không cổng có trung vị 14.5 bước.

## H03 (theory-check) — chưa kiểm chứng

Khi bộ nhớ đã biểu diễn được tín hiệu (SYN-REDUND), các khối dư thừa không được chứng nhận quá α.

- **Ủng hộ nếu:** false_consolidation ≤ α + 3·SE.
- **Bác bỏ nếu:** Vượt.
- **Học được gì dù kết quả thế nào:** Δ = h − W h có thực sự loại phần trùng lặp không.
- **Job kiểm chứng:** J1.2, J3.1

## H04 (performance) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

EGC không bao giờ tệ hơn hệ chỉ-bộ-nhớ có ý nghĩa (Hệ quả 2), trên dữ liệu thật.

- **Ủng hộ nếu:** 0 trường hợp tệ hơn có ý nghĩa.
- **Bác bỏ nếu:** ≥ 1 trường hợp.
- **Học được gì dù kết quả thế nào:** Bảo đảm lý thuyết có chuyển sang refit thực tế không.
- **Job kiểm chứng:** J1.5, J3.2
- **Bằng chứng hiện có:** Smoke tổng hợp: EGC(S) ≤ memory ở mọi cấu hình; σ=4: EGC-refit = memory (0 bước chứng nhận).

## H05 (mechanism) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Lượng hợp nhất (số bước được chứng nhận) giảm đơn điệu khi khả năng dự đoán giảm (σ tăng).

- **Ủng hộ nếu:** Đơn điệu qua 3 mức σ, 5 seed.
- **Bác bỏ nếu:** Không đơn điệu.
- **Học được gì dù kết quả thế nào:** Cổng có thực sự đo khả năng dự đoán (dự đoán Go-CLS).
- **Job kiểm chứng:** J1.3
- **Bằng chứng hiện có:** Smoke: σ=0.5 → 16/32/16 bước; σ=4 → 0/0/0 bước (n=1000, 3 seed).

## H06 (mechanism) — sơ bộ lẫn lộn

Gain của EGC so với bộ nhớ thuần đạt cực đại ở n vừa (không đơn điệu theo n).

- **Ủng hộ nếu:** Cực đại nội tại trong {300, 1000, 5000}.
- **Bác bỏ nếu:** Đơn điệu.
- **Học được gì dù kết quả thế nào:** Vùng n nào nên dùng.
- **Job kiểm chứng:** J2.3
- **Bằng chứng hiện có:** Smoke: gain tương đối n=500: 12% (chỉ 1/3 seed có chứng nhận); n=2000: 48%. Chưa có n lớn.

## H07 (mechanism) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Xếp hạng pha trộn (β=0.5) cải thiện ngoại suy so với chỉ gain hệ kép (β=0), không thiệt trong vùng.

- **Ủng hộ nếu:** Ngoại suy tốt hơn ≥ 10%, trong vùng không tệ hơn 2%.
- **Bác bỏ nếu:** Không cải thiện.
- **Học được gì dù kết quả thế nào:** Gain hệ kép đơn thuần có thiên vị khối 'bù cho bộ nhớ' không.
- **Job kiểm chứng:** J1.6
- **Bằng chứng hiện có:** 1 seed (n=2000): β=0 → 0.588 / 1.005; β=0.5 → 0.606 / 0.864 (trong vùng / ngoại suy, không cổng mới lạ).

## H08 (mechanism) — sơ bộ lẫn lộn

Cổng mới lạ giảm sai số ngoại suy mà không làm tệ trong vùng.

- **Ủng hộ nếu:** ≥ 10% ngoại suy, ≤ 2% trong vùng.
- **Bác bỏ nếu:** Ngược lại.
- **Học được gì dù kết quả thế nào:** Bộ nhớ có cần biết 'mình không biết'.
- **Job kiểm chứng:** J1.4
- **Bằng chứng hiện có:** Smoke n=2000, 3 seed: có/không cổng 0.609 / 0.647 (trong vùng), 1.058 / 1.135 (ngoại suy) — cải thiện 7%, dưới ngưỡng 10%.

## H09 (performance) — chưa kiểm chứng

Trên dịch chuyển thật, EGC có khoảng OOD nhỏ hơn bộ nhớ thuần.

- **Ủng hộ nếu:** ≥ 3/4 bộ.
- **Bác bỏ nếu:** ≤ 1/4.
- **Học được gì dù kết quả thế nào:** Phân vai nội suy/ngoại suy có giá trị thực tế.
- **Job kiểm chứng:** J2.4

## H10 (performance) — sơ bộ lẫn lộn

EGC (bộ nhớ kernel) không tệ hơn HGB mặc định > 10% trên đa số bộ nhỏ–vừa.

- **Ủng hộ nếu:** ≥ 4/6.
- **Bác bỏ nếu:** ≤ 2/6.
- **Học được gì dù kết quả thế nào:** Bộ nhớ kernel có đủ làm nền không, hay bắt buộc TFM.
- **Job kiểm chứng:** J1.5
- **Bằng chứng hiện có:** Tổng hợp: n=2000 EGC-refit 0.609 vs HGB 0.635 (tốt hơn); n=500 1.240 vs 0.870 (tệ hơn 43%); σ=0.5 0.719 vs 0.653.

## H11 (mechanism) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Tổn hại khi cắt bỏ bộ nhớ (lesion) giảm khi lượng hợp nhất tăng (amnesia phân bậc).

- **Ủng hộ nếu:** Tổn hại giảm theo k ở σ thấp; lớn và phẳng ở σ cao.
- **Bác bỏ nếu:** Không có cấu trúc.
- **Học được gì dù kết quả thế nào:** Diễn giải CLS cho mô hình học máy.
- **Job kiểm chứng:** J1.3, J1.7, J3.6
- **Bằng chứng hiện có:** Smoke: σ=0.5 lesion 0.866 vs đầy đủ 0.719 (+20%); σ=4 (0 bước) lesion 2.185 vs 1.660 (+32%).

## H12 (performance) — chưa kiểm chứng

EGC-TFM không bao giờ tệ hơn TFM có ý nghĩa và cải thiện ≥ 20% bộ.

- **Ủng hộ nếu:** 0 thua có ý nghĩa; ≥ 20% thắng.
- **Bác bỏ nếu:** Có thua, hoặc < 5% thắng.
- **Học được gì dù kết quả thế nào:** Giá trị thực tiễn khi nền là SOTA.
- **Job kiểm chứng:** J2.0, J2.1, J3.2

## H13 (mechanism) — chưa kiểm chứng

Cải thiện của EGC-TFM tập trung ở bộ có thành phần thấp chiều mạnh hoặc có miền test lệch.

- **Ủng hộ nếu:** Tương quan dương giữa gain và R² của mô hình cộng tính.
- **Bác bỏ nếu:** Không tương quan.
- **Học được gì dù kết quả thế nào:** Khi nào nên dùng.
- **Job kiểm chứng:** J2.1, J3.2

## H14 (ablation) — chưa kiểm chứng

Mỗi thành phần (cổng, cross-fit trung thực, β, cổng mới lạ, refit) có đóng góp không âm.

- **Ủng hộ nếu:** Không biến thể nào thắng mặc định có ý nghĩa.
- **Bác bỏ nếu:** Có.
- **Học được gì dù kết quả thế nào:** Đơn giản hóa.
- **Job kiểm chứng:** J2.2

## H15 (mechanism) — chưa kiểm chứng

Lõi G ổn định hơn bộ nhớ giữa các môi trường.

- **Ủng hộ nếu:** Sai khác dự đoán G giữa môi trường < bộ nhớ.
- **Bác bỏ nếu:** Ngược lại.
- **Học được gì dù kết quả thế nào:** G có phải 'quy luật' không.
- **Job kiểm chứng:** J2.4

## H16 (performance) — chưa kiểm chứng

Khối do LLM đề xuất tăng số bước được chứng nhận trên bộ có tên cột có nghĩa.

- **Ủng hộ nếu:** ≥ 1 khối LLM được chứng nhận trên ≥ 3/6.
- **Bác bỏ nếu:** 0.
- **Học được gì dù kết quả thế nào:** Prior ngữ nghĩa có ích dưới cổng.
- **Job kiểm chứng:** J2.5

## H17 (mechanism) — chưa kiểm chứng

Không cổng, khối LLM tạo khoảng test−validation lớn hơn có cổng.

- **Ủng hộ nếu:** Khoảng lớn hơn có ý nghĩa.
- **Bác bỏ nếu:** Không khác.
- **Học được gì dù kết quả thế nào:** Cổng chống overfitting tìm kiếm.
- **Job kiểm chứng:** J2.5

## H18 (performance) — chưa kiểm chứng

EGC phân loại ≥ bộ nhớ thuần về log-loss.

- **Ủng hộ nếu:** 6/6 không thua.
- **Bác bỏ nếu:** Thua.
- **Học được gì dù kết quả thế nào:** Mở rộng.
- **Job kiểm chứng:** J2.6

## H19 (interpretability) — chưa kiểm chứng

Khối được chứng nhận tương ứng thành phần thật (precision ≥ 0.9).

- **Ủng hộ nếu:** ≥ 0.9.
- **Bác bỏ nếu:** < 0.7.
- **Học được gì dù kết quả thế nào:** G có ý nghĩa khoa học.
- **Job kiểm chứng:** J2.7
- **Bằng chứng hiện có:** Smoke: khối đầu tiên thường là PAIR(3,4) và LIN — khớp thành phần sin(2π x3 x4) và 3x0.

## H20 (engineering) — chưa kiểm chứng

Chi phí khả thi đến n=20000 (Nyström hoặc TFM).

- **Ủng hộ nếu:** < 30 phút.
- **Bác bỏ nếu:** Không chạy.
- **Học được gì dù kết quả thế nào:** Phạm vi áp dụng.
- **Job kiểm chứng:** J2.8
- **Bằng chứng hiện có:** Smoke: 3 s (n=500), 10 s (n=2000) trên 2 lõi CPU.

## H21 (theory-check) — chưa kiểm chứng

Với f = thành phần cộng tính thấp chiều + nhiễu, sai số EGC giảm theo n với độ dốc ít phụ thuộc d hơn bộ nhớ thuần (Mệnh đề 9).

- **Ủng hộ nếu:** Độ dốc khác có ý nghĩa giữa d=5 và d=20 cho bộ nhớ, không cho EGC.
- **Bác bỏ nếu:** Không khác.
- **Học được gì dù kết quả thế nào:** Lý thuyết 'giảm tốc độ' có hiện ra ở n hữu hạn không.
- **Job kiểm chứng:** J2.3, J3.5

## H22 (mechanism) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Ở SNR thấp, hợp nhất toàn phần không cổng tệ hơn hợp nhất có cổng (dự đoán overfit của Go-CLS).

- **Ủng hộ nếu:** EGC < EGC-path về RMSE ở σ=4.
- **Bác bỏ nếu:** Không khác hoặc ngược.
- **Học được gì dù kết quả thế nào:** Cổng là thành phần cần thiết.
- **Job kiểm chứng:** J1.3, J3.6
- **Bằng chứng hiện có:** Smoke σ=4: EGC(S) 1.750 vs EGC-path 1.949; EGC-refit 1.660 vs HGB 1.770, ECL-v1 2.023 (n=1000, 3 seed).

## H23 (mechanism) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Refit trên S∪V cải thiện so với mô hình chỉ fit trên S mà không đảo ngược thứ tự so với baseline.

- **Ủng hộ nếu:** Refit tốt hơn ở ≥ 80% cấu hình.
- **Bác bỏ nếu:** < 50%.
- **Học được gì dù kết quả thế nào:** Giá của tách V có lấy lại được không.
- **Job kiểm chứng:** J1.4
- **Bằng chứng hiện có:** Smoke: refit tốt hơn S-only ở mọi cấu hình có ≥ 1 bước chứng nhận.

## H24 (diagnostic) — sơ bộ ủng hộ (cỡ mẫu nhỏ)

Ở SNR cao, giới hạn của EGC kernel không phải số bước tối đa mà là việc bộ nhớ hấp thụ tín hiệu mà khối cấu trúc học hiệu quả hơn.

- **Ủng hộ nếu:** Tăng max_steps không đổi kết quả; giảm cường độ bộ nhớ (λ lớn hơn) cải thiện.
- **Bác bỏ nếu:** Tăng max_steps cải thiện.
- **Học được gì dù kết quả thế nào:** Thiết kế bộ nhớ (độ trơn) là đòn bẩy chính.
- **Job kiểm chứng:** J2.2
- **Bằng chứng hiện có:** Theo dõi σ=0.5: max_steps 32 → 64 cho kết quả giống hệt (0.719 / 1.008) vì checkpoint được chứng nhận vẫn là 16/32/16. Phần 'giảm cường độ bộ nhớ' chưa kiểm tra.
