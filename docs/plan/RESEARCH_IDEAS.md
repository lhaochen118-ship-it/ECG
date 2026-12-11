# RESEARCH_IDEAS — EGC (Evidence-Gated Consolidation) v2.0 — engine chứng nhận ECL

Không gian ý tưởng V2 (mở rộng). 50 ý tưởng theo 5 hướng A–E, từ ML, thống kê, khoa học thần kinh, vật lý, sinh học tiến hóa, kinh tế học. Ý tưởng được chọn: **I01 (EGC)**.

## Hướng A — Method-driven

### I02. ECL-v1 làm engine chứng nhận

- **Vấn đề:** Thay đổi cấu trúc được chấp nhận theo training/validation không có bảo đảm.
- **Scientific motivation:** Kết quả V1: e-process betting + fixed-sequence giữ FWER trên đường boosting.
- **Mathematical intuition:** Mỗi bước là giả thuyết H0: R(f+Δ) ≥ R(f) − γ.
- **Cơ chế:** Giữ nguyên Định lý 1–5; trong V2 là thành phần cổng của EGC.
- **Khác biệt với prior art:** ScoreStop, Amoukou et al. 2026, HCPI/Seldonian (xem V1 §11).
- **Lợi ích tiềm năng:** Tái dùng lý thuyết đã có.
- **Trường hợp có thể thất bại:** Power thấp ở n_V nhỏ.
- **Khả năng triển khai:** Đã cài đặt.
- **Phương pháp kiểm chứng:** J1.1, J1.2.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình (là nền).

### I03. Sửa xung đột prior của TFM có chứng nhận

- **Vấn đề:** TFM được tiền huấn luyện trên prior tổng hợp; khi dữ liệu thật mâu thuẫn prior (ví dụ xu hướng tuyến tính ngoài miền), TFM sai có hệ thống.
- **Scientific motivation:** TFM-Retouche và test-time training cho thấy sửa nhẹ quanh TFM có ích nhưng dựa vào validation thường.
- **Mathematical intuition:** Thành phần G là chính 'phần sửa prior' — chỉ thêm khi bằng chứng đủ.
- **Cơ chế:** EGC với F = TFM; thư viện khối gồm LIN và SHAPE trên các cột.
- **Khác biệt với prior art:** TFM-Retouche (sửa trong không gian đầu vào, lùi về khi validation không cải thiện) – không có bảo đảm anytime; PFN-Boost – không có cổng.
- **Lợi ích tiềm năng:** Bảo đảm không làm tệ TFM.
- **Trường hợp có thể thất bại:** TFM đã tốt gần tối ưu; ít chỗ để sửa.
- **Khả năng triển khai:** Trung bình – cần GPU cho n lớn.
- **Phương pháp kiểm chứng:** J2.0, J2.1.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Cao (thực tiễn).

### I06. UQ bằng martingale posterior cho hệ kép

- **Vấn đề:** EGC chưa cho khoảng tin cậy dự đoán.
- **Scientific motivation:** Martingale posterior [R109]; Nagler & Rügamer 2025 [R78]; TabMGP [R79].
- **Mathematical intuition:** Bộ nhớ sinh dữ liệu tương lai; G cố định sau chứng nhận.
- **Cơ chế:** Lấy mẫu dự đoán tuần tự từ F, refit G-replay.
- **Khác biệt với prior art:** Các công trình trên chỉ cho TFM đơn lẻ.
- **Lợi ích tiềm năng:** UQ phân rã: bất định của cấu trúc vs bộ nhớ.
- **Trường hợp có thể thất bại:** Đắt.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D22.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.

### I09. Bộ nhớ kernel trong không gian thứ hạng

- **Vấn đề:** Kernel RBF trên đặc trưng chuẩn hóa nhạy với phân phối lệch và ngoại lai.
- **Scientific motivation:** Biến đổi thứ hạng (copula) ổn định, phổ biến trong thống kê phi tham số.
- **Mathematical intuition:** Khoảng cách trên rank làm bộ nhớ bất biến với biến đổi đơn điệu.
- **Cơ chế:** Thay _z() bằng rank/(n+1).
- **Khác biệt với prior art:** TabR/ModernNCA [R103, R104] học metric; không dùng như bộ nhớ trong hệ kép.
- **Lợi ích tiềm năng:** Rẻ.
- **Trường hợp có thể thất bại:** Mất thông tin khoảng cách.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D16.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp–trung bình.

### I12. Tổ hợp TFM có chứng nhận

- **Vấn đề:** Tanna et al. 2026: TFM hiện đại rất dư thừa (Q-statistic ≈ 0.96), stacking làm hỏng calibration.
- **Scientific motivation:** Chỉ thêm thành viên khi bằng chứng cho thấy cải thiện.
- **Mathematical intuition:** Thành viên mới = khối; cổng EGC.
- **Cơ chế:** Thư viện khối = dự đoán OOF của TFM khác.
- **Khác biệt với prior art:** Greedy ensemble selection (Caruana et al. 2004) không có bảo đảm.
- **Lợi ích tiềm năng:** Tránh bẫy calibration.
- **Trường hợp có thể thất bại:** Gain rất nhỏ (trần đa dạng).
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D07.
- **Chi phí:** Cao (nhiều TFM).
- **Tiềm năng đóng góp:** Thấp–trung bình.

### I13. Chọn ngữ cảnh cho TFM như truy hồi có chứng nhận

- **Vấn đề:** TFM giới hạn kích thước ngữ cảnh; n lớn cần chọn ngữ cảnh.
- **Scientific motivation:** Ye et al. 2025: chia để trị ở test-time nới giới hạn TFM.
- **Mathematical intuition:** Ngữ cảnh cục bộ = bộ nhớ cục bộ; G toàn cục.
- **Cơ chế:** kNN-context cho F; G hợp nhất xu hướng toàn cục.
- **Khác biệt với prior art:** Truy hồi ngữ cảnh cho TFM có sẵn; điểm mới là phân vai toàn cục/cục bộ có cổng.
- **Lợi ích tiềm năng:** Mở rộng n.
- **Trường hợp có thể thất bại:** Chi phí truy hồi.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** J2.8, backlog D18.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.

### I20. Feature engineering có chứng nhận

- **Vấn đề:** AFE chọn đặc trưng theo CV → tuyên bố sai.
- **Scientific motivation:** Matsukawa et al. 2024 dùng selective inference cho mô hình tuyến tính.
- **Mathematical intuition:** E-process thay p-value hậu chọn lọc, không cần mô hình tuyến tính.
- **Cơ chế:** Mỗi đặc trưng sinh ra → khối LIN/SHAPE trên đặc trưng đó.
- **Khác biệt với prior art:** Matsukawa et al. 2024; CAAFE.
- **Lợi ích tiềm năng:** Áp dụng cho mọi learner.
- **Trường hợp có thể thất bại:** Power.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J2.5.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I32. Chứng nhận dưới dịch chuyển hiệp biến

- **Vấn đề:** Bảo đảm chỉ đúng dưới phân phối P.
- **Scientific motivation:** Conformal dưới covariate shift dùng trọng số.
- **Mathematical intuition:** Betting có trọng số w(x) bị chặn.
- **Cơ chế:** Z_i ← w(x_i) Z_i / sup w.
- **Khác biệt với prior art:** Tibshirani et al. 2019 (conformal).
- **Lợi ích tiềm năng:** Mở rộng bảo đảm.
- **Trường hợp có thể thất bại:** Trọng số ước lượng.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D17.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I33. Chứng nhận chủ động (active)

- **Vấn đề:** Nhãn V đắt.
- **Scientific motivation:** Active testing.
- **Mathematical intuition:** Chọn điểm V có |Δ| lớn để gán nhãn (với trọng số đúng).
- **Cơ chế:** Lấy mẫu quan trọng.
- **Khác biệt với prior art:** Active testing (Kossen et al.).
- **Lợi ích tiềm năng:** Ít nhãn hơn.
- **Trường hợp có thể thất bại:** Phương sai trọng số.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D20.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I34. Conformal cho hệ kép

- **Vấn đề:** Thiếu khoảng dự đoán.
- **Scientific motivation:** Split conformal cần dữ liệu độc lập.
- **Mathematical intuition:** Dùng V sau chứng nhận (không ảnh hưởng tính hợp lệ của conformal nếu dùng phần V chưa đọc).
- **Cơ chế:** Phần V còn lại khi e-process dừng sớm.
- **Khác biệt với prior art:** Conformal chuẩn.
- **Lợi ích tiềm năng:** UQ rẻ.
- **Trường hợp có thể thất bại:** Phần V còn lại nhỏ.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D22.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I38. EGC phân loại (bộ nhớ trên logit)

- **Vấn đề:** V2 prototype chỉ hồi quy.
- **Scientific motivation:** Phần lớn TabArena là phân loại.
- **Mathematical intuition:** Bộ nhớ trên phần dư gradient log-loss.
- **Cơ chế:** Log-loss bị cắt cho chứng nhận (V1).
- **Khác biệt với prior art:** —
- **Lợi ích tiềm năng:** Phạm vi.
- **Trường hợp có thể thất bại:** Bộ nhớ kernel trên logit kém.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J2.6.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

## Hướng B — Discovery-driven

### I11. RWK: học kernel nhân chứng (từ V1)

- **Vấn đề:** Chọn kernel theo loss overfit ở n nhỏ.
- **Scientific motivation:** Kiểm định MMR: hàm nhân chứng ≈ gradient hàm.
- **Mathematical intuition:** Chọn đặc trưng theo power bác bỏ.
- **Cơ chế:** Xem V1 I21.
- **Khác biệt với prior art:** RFM/AGOP.
- **Lợi ích tiềm năng:** Bộ nhớ tốt hơn cho EGC.
- **Trường hợp có thể thất bại:** O(n²).
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D21.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.

### I18. Đường cong lesion như công cụ chẩn đoán

- **Vấn đề:** Không biết mô hình dựa vào 'ghi nhớ' hay 'quy luật'.
- **Scientific motivation:** Amnesia phân bậc trong thần kinh học.
- **Mathematical intuition:** Tỉ lệ sai số khi bỏ F = mức phụ thuộc vào bộ nhớ.
- **Cơ chế:** predict(memory=False).
- **Khác biệt với prior art:** Ablation thông thường; không có diễn giải CLS.
- **Lợi ích tiềm năng:** Chẩn đoán miễn phí.
- **Trường hợp có thể thất bại:** Diễn giải phụ thuộc thư viện khối.
- **Khả năng triển khai:** Cao – đã cài.
- **Phương pháp kiểm chứng:** J1.7.
- **Chi phí:** Rất thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I21. So sánh e-process vs selective inference cho AFE

- **Vấn đề:** Chưa rõ phương pháp nào mạnh hơn khi cả hai hợp lệ.
- **Scientific motivation:** Cùng mục tiêu kiểm soát phát hiện sai.
- **Mathematical intuition:** Selective inference dùng toàn dữ liệu; e-process tách V.
- **Cơ chế:** Mô phỏng mô hình tuyến tính.
- **Khác biệt với prior art:** Matsukawa et al. 2024.
- **Lợi ích tiềm năng:** Hiểu đánh đổi split vs điều kiện hóa.
- **Trường hợp có thể thất bại:** —
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D28.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp–trung bình.

### I23. Hợp nhất trễ kiểu grokking

- **Vấn đề:** Varma et al.: grokking xảy ra khi mạch tổng quát hiệu quả hơn mạch ghi nhớ.
- **Scientific motivation:** EGC có thể tái hiện hiện tượng: cấu trúc được chứng nhận muộn khi n tăng.
- **Mathematical intuition:** Điểm chuyển xảy ra khi gain cấu trúc vượt ngưỡng bằng chứng.
- **Cơ chế:** Theo dõi số bước chứng nhận theo n.
- **Khác biệt với prior art:** Grokking ở mạng nơ-ron.
- **Lợi ích tiềm năng:** Hiểu chuyển pha ghi nhớ → tổng quát.
- **Trường hợp có thể thất bại:** Tương tự chỉ là hình thức.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J2.3.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I36. Định giá dữ liệu theo bằng chứng hợp nhất

- **Vấn đề:** Điểm nào đóng góp vào quy luật?
- **Scientific motivation:** Data valuation.
- **Mathematical intuition:** Đóng góp của điểm vào log-wealth.
- **Cơ chế:** Phân rã log e-process theo điểm V.
- **Khác biệt với prior art:** Data Shapley.
- **Lợi ích tiềm năng:** Rẻ.
- **Trường hợp có thể thất bại:** Chỉ cho V.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp.

### I43. Ước lượng trần nhiễu để biết khi nào dừng

- **Vấn đề:** Không biết còn bao nhiêu tín hiệu.
- **Scientific motivation:** Go-CLS: khả năng dự đoán quyết định mức hợp nhất.
- **Mathematical intuition:** Phương sai LOO của bộ nhớ ≈ nhiễu + sai số ước lượng.
- **Cơ chế:** Báo cáo kèm mô hình.
- **Khác biệt với prior art:** Noise ceiling trong thần kinh học.
- **Lợi ích tiềm năng:** Chẩn đoán.
- **Trường hợp có thể thất bại:** Ước lượng thiên lệch.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J1.3.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp–trung bình.

### I44. Kiểm toán tuyên bố SOTA bằng e-values

- **Vấn đề:** Benchmark tabular chọn cấu hình nhiều lần trên cùng tập.
- **Scientific motivation:** Overtuning (Schneider et al. 2025).
- **Mathematical intuition:** Tính e-value cho mỗi tuyên bố 'A tốt hơn B'.
- **Cơ chế:** Công cụ phân tích.
- **Khác biệt với prior art:** Demšar 2006.
- **Lợi ích tiềm năng:** Cộng đồng.
- **Trường hợp có thể thất bại:** Không phải thuật toán.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D26.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I50. Hợp nhất toàn phần không cổng như đối chứng khoa học

- **Vấn đề:** Cần chứng minh cổng có tác dụng chứ không chỉ là thêm khối.
- **Scientific motivation:** Go-CLS dự đoán hợp nhất toàn phần overfit ở SNR thấp.
- **Mathematical intuition:** Đường đi không cổng (EGC-path) là đối chứng tự nhiên.
- **Cơ chế:** predict(path=True).
- **Khác biệt với prior art:** —
- **Lợi ích tiềm năng:** Kiểm chứng trung tâm.
- **Trường hợp có thể thất bại:** —
- **Khả năng triển khai:** Cao – đã cài.
- **Phương pháp kiểm chứng:** J1.3, J2.2.
- **Chi phí:** Rất thấp.
- **Tiềm năng đóng góp:** Cao (bằng chứng khoa học).

## Hướng C — First-principles reconstruction

### I08. Cổng phát hiện đối xứng

- **Vấn đề:** Bất biến (đối xứng) là inductive bias mạnh nhưng phải biết trước.
- **Scientific motivation:** LieGAN học đối xứng từ dữ liệu; chưa có chứng nhận.
- **Mathematical intuition:** Khối 'tổng hợp theo nhóm' chỉ được thêm khi bằng chứng cho thấy bất biến cải thiện risk.
- **Cơ chế:** Ứng viên: hàm của đặc trưng bất biến (tổng, chuẩn, tỉ số).
- **Khác biệt với prior art:** LieGAN (Yang et al. 2023).
- **Lợi ích tiềm năng:** Ngoại suy theo đối xứng.
- **Trường hợp có thể thất bại:** Không gian nhóm quá lớn.
- **Khả năng triển khai:** Thấp–trung bình.
- **Phương pháp kiểm chứng:** Backlog D27.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.

### I10. Học biểu diễn theo V-information

- **Vấn đề:** Thông tin Shannon không tính đến giới hạn tính toán của người dùng thông tin.
- **Scientific motivation:** V-information (Xu et al. 2020): thông tin 'dùng được' bởi một lớp dự đoán.
- **Mathematical intuition:** Gain hệ kép chính là V-information mà G thêm vào khi F đã có.
- **Cơ chế:** Diễn giải lý thuyết cho cổng; ước lượng có điều kiện.
- **Khác biệt với prior art:** V-info dùng cho độ khó dữ liệu (Ethayarajh et al. 2022), chưa dùng làm cổng học.
- **Lợi ích tiềm năng:** Ngôn ngữ lý thuyết thống nhất.
- **Trường hợp có thể thất bại:** Chủ yếu là diễn giải.
- **Khả năng triển khai:** Cao (lý thuyết).
- **Phương pháp kiểm chứng:** Mục 16.4.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I15. Switching tiền định (prequential) giữa bộ nhớ và cấu trúc

- **Vấn đề:** Cấu trúc tốt ở n nhỏ, bộ nhớ tốt ở n lớn (hoặc ngược lại) – vấn đề 'catch-up'.
- **Scientific motivation:** Switch distribution (van Erven et al.) [R100] giải AIC–BIC dilemma; dự đoán phổ quát kiểu Solomonoff [R98] là giới hạn lý tưởng của trộn mô hình.
- **Mathematical intuition:** Trọng số giữa F và G theo lịch sử dự đoán tuần tự.
- **Cơ chế:** Thay cổng cứng bằng mixture có switching; vẫn là e-process.
- **Khác biệt với prior art:** Switch distribution [R100] cho chọn mô hình, chưa cho hệ kép.
- **Lợi ích tiềm năng:** Mượt hơn cổng nhị phân.
- **Trường hợp có thể thất bại:** Mất tính 'cấu trúc tường minh'.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D19.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I19. Hợp đồng ngoại suy: cấu trúc ngoại suy, bộ nhớ nội suy

- **Vấn đề:** Không có nguyên tắc phân vai giữa thành phần nội suy và ngoại suy.
- **Scientific motivation:** Các phương pháp OOD tabular không thắng ERM ổn định (Wild-Tab, TableShift).
- **Mathematical intuition:** Ngoài vùng, chỉ thành phần có bằng chứng cấu trúc nên được tin.
- **Cơ chế:** Kết hợp I01 + I04.
- **Khác biệt với prior art:** Nghiên cứu OOD tabular tập trung vào huấn luyện bền vững, không vào phân vai.
- **Lợi ích tiềm năng:** Ngoại suy an toàn hơn.
- **Trường hợp có thể thất bại:** Cấu trúc cộng tính không ngoại suy đúng nếu f thật không cộng tính.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J1.4, J2.4.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình–cao.

### I22. Phép chiếu multi-index có chứng nhận

- **Vấn đề:** Hàm phụ thuộc vài hướng ẩn (multi-index) – khó học bằng khối trục tọa độ.
- **Scientific motivation:** Khảo sát Bruna & Hsu 2025 về thuật toán multi-index.
- **Mathematical intuition:** Khối = hàm 1-D của wᵀx với w ước lượng trên S (SIR/gradient).
- **Cơ chế:** Thêm loại khối PROJ.
- **Khác biệt với prior art:** Projection pursuit regression (cũ); chưa có cổng.
- **Lợi ích tiềm năng:** Mở rộng thư viện.
- **Trường hợp có thể thất bại:** Ước lượng w nhiễu.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D23.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I24. Mã hai phần MDL: chi phí bộ nhớ vs chi phí cấu trúc

- **Vấn đề:** Không có đơn vị chung so sánh ghi nhớ và quy luật.
- **Scientific motivation:** MDL (Grünwald 2007); e-value ↔ độ dài mã.
- **Mathematical intuition:** log e-value = số bit nén thêm nhờ cấu trúc.
- **Cơ chế:** Diễn giải Định lý 6 bằng độ dài mã.
- **Khác biệt với prior art:** MDL cho chọn mô hình.
- **Lợi ích tiềm năng:** Lý thuyết.
- **Trường hợp có thể thất bại:** —
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Mục 16.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I31. Cổng bất biến nhân quả (đa môi trường)

- **Vấn đề:** Quy luật chỉ đúng trong một môi trường không nên được hợp nhất.
- **Scientific motivation:** Invariant causal prediction.
- **Mathematical intuition:** Chứng nhận đồng thời trên nhiều môi trường.
- **Cơ chế:** Một e-process mỗi môi trường, lấy min.
- **Khác biệt với prior art:** ICP (Peters et al.).
- **Lợi ích tiềm năng:** Ngoại suy theo môi trường.
- **Trường hợp có thể thất bại:** Cần nhãn môi trường; power giảm.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** J2.4 (một phần), backlog D17.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình–cao.

### I45. Cận PAC-Bayes nén cho cấu trúc đã hợp nhất

- **Vấn đề:** Không có cận tổng quát hóa cho G.
- **Scientific motivation:** Lotfi et al. 2024: cận nén không rỗng cho LLM.
- **Mathematical intuition:** G nhỏ (vài chục khối) → độ dài mô tả ngắn → cận chặt.
- **Cơ chế:** Tính cận nén song song với chứng nhận.
- **Khác biệt với prior art:** PAC-Bayes nén.
- **Lợi ích tiềm năng:** Bảo đảm bổ sung không cần V.
- **Trường hợp có thể thất bại:** Cận lỏng.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D29.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I48. Đường cong học đơn điệu nhờ hợp nhất có cổng

- **Vấn đề:** Learner không đơn điệu theo n.
- **Scientific motivation:** Bousquet et al. 2022; Viering et al. 2020.
- **Mathematical intuition:** Mỗi lần cập nhật được chứng nhận → đơn điệu với xác suất cao.
- **Cơ chế:** Kế thừa Hệ quả 1 (V1).
- **Khác biệt với prior art:** Monotone learning.
- **Lợi ích tiềm năng:** Lý thuyết.
- **Trường hợp có thể thất bại:** Bảo đảm chỉ với xác suất ≥ 1−α.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J2.3.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

## Hướng D — Cross-disciplinary

### I04. Cổng mới lạ của bộ nhớ (hippocampal novelty)

- **Vấn đề:** Bộ nhớ kernel/kNN vẫn đóng góp mạnh khi truy vấn nằm ngoài vùng dữ liệu, gây sai số ngoại suy.
- **Scientific motivation:** Hồi hải mã phát hiện mới lạ; với kích thích mới, hệ thống dựa vào tri thức tổng quát hơn là ký ức cụ thể.
- **Mathematical intuition:** Hệ số quen thuộc s(x) = min(1, mean_j k(x,x_j)/q05) đo mật độ ngữ cảnh; bộ nhớ nhân với s(x).
- **Cơ chế:** KernelMemory.weights(): W ← s(x)·W; q05 tính chỉ từ ngữ cảnh (không nhìn V).
- **Khác biệt với prior art:** Phát hiện OOD theo mật độ là cũ; điểm mới là dùng nó để điều phối giữa bộ nhớ và cấu trúc đã chứng nhận.
- **Lợi ích tiềm năng:** Smoke: giảm RMSE ngoại suy 1.135 → 1.058 và trong vùng 0.647 → 0.609 (n=2000, 3 seed).
- **Trường hợp có thể thất bại:** Khi d lớn, mật độ kernel kém thông tin.
- **Khả năng triển khai:** Cao – đã cài đặt.
- **Phương pháp kiểm chứng:** J1.4, J2.2.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I16. Hợp nhất qua replay (giấc ngủ)

- **Vấn đề:** G chỉ học từ dữ liệu thật; ở n nhỏ thiếu mẫu.
- **Scientific motivation:** Trong CLS, hồi hải mã 'phát lại' ký ức để huấn luyện vỏ não; REMERGE.
- **Mathematical intuition:** Sinh mẫu giả từ F (đã khử nhiễu) để fit khối G.
- **Cơ chế:** Fit khối trên (X_replay, F(X_replay)); chứng nhận vẫn trên V thật.
- **Khác biệt với prior art:** Generative replay trong continual learning; không có cổng.
- **Lợi ích tiềm năng:** Khối mượt hơn.
- **Trường hợp có thể thất bại:** Khuếch đại thiên lệch của F.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D20.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I17. Hợp nhất từng phần tối ưu theo khả năng dự đoán

- **Vấn đề:** Go-CLS chỉ ra mức hợp nhất tối ưu phụ thuộc SNR.
- **Scientific motivation:** Cổng nhị phân chỉ xấp xỉ quy tắc tối ưu liên tục.
- **Mathematical intuition:** η của bước hợp nhất = hệ số co (shrinkage) tối ưu ước lượng từ OOF.
- **Cơ chế:** Line search η trên S đã đóng vai trò này; kiểm tra định lượng.
- **Khác biệt với prior art:** Go-CLS (tuyến tính, phân tích).
- **Lợi ích tiềm năng:** Nối thẳng với lý thuyết thần kinh.
- **Trường hợp có thể thất bại:** Không khớp ngoài mô hình tuyến tính.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J3.6.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình–cao (khoa học).

### I25. Phân tầng phần dư kiểu predictive coding

- **Vấn đề:** Học phần dư nhiều tầng không có tiêu chí dừng.
- **Scientific motivation:** Predictive coding (Rao & Ballard 1999) [R108]: mỗi tầng dự đoán lỗi của tầng dưới.
- **Mathematical intuition:** F là tầng lỗi; G là tầng dự đoán.
- **Cơ chế:** EGC là trường hợp hai tầng; mở rộng nhiều tầng.
- **Khác biệt với prior art:** Mạng predictive coding.
- **Lợi ích tiềm năng:** Kiến trúc tổng quát.
- **Trường hợp có thể thất bại:** Phức tạp.
- **Khả năng triển khai:** Thấp.
- **Phương pháp kiểm chứng:** Backlog D30.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Thấp–trung bình.

### I26. Thô hóa kiểu nhóm tái chuẩn hóa (RG)

- **Vấn đề:** Đặc trưng chiều cao chứa cấu trúc đa thang.
- **Scientific motivation:** RG trong vật lý thống kê.
- **Mathematical intuition:** Khối = trung bình nhóm đặc trưng tương quan.
- **Cơ chế:** Thêm khối COARSE.
- **Khác biệt với prior art:** Liên hệ RG–deep learning là diễn giải.
- **Lợi ích tiềm năng:** Giảm chiều có diễn giải.
- **Trường hợp có thể thất bại:** Tabular hiếm khi có thang tự nhiên.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D31.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp.

### I27. Hiệu ứng Baldwin: đồng hóa di truyền của hành vi học được

- **Vấn đề:** Khi nào một hành vi học được (linh hoạt) trở thành bẩm sinh (cứng)?
- **Scientific motivation:** Sinh học tiến hóa: hành vi học được lặp lại ổn định có thể bị đồng hóa.
- **Mathematical intuition:** Đúng cấu trúc của EGC: bộ nhớ = học trong đời, G = bẩm sinh, cổng = áp lực chọn lọc.
- **Cơ chế:** Diễn giải; gợi ý ngưỡng γ > 0 như chi phí của tính cứng.
- **Khác biệt với prior art:** Mô phỏng Hinton–Nowlan (1987).
- **Lợi ích tiềm năng:** Trực giác cho γ.
- **Trường hợp có thể thất bại:** Chỉ là ẩn dụ.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Mục 7.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp.

### I28. Thị trường giả thuyết theo của cải (betting)

- **Vấn đề:** Nhiều bộ đề xuất (cây, LLM, ký hiệu) cạnh tranh ngân sách bằng chứng.
- **Scientific motivation:** Kinh tế học: phân bổ vốn theo hiệu quả quá khứ; e-process là của cải.
- **Mathematical intuition:** Ngân sách V phân theo log-wealth của mỗi bộ đề xuất.
- **Cơ chế:** Mixture e-process theo bộ đề xuất.
- **Khác biệt với prior art:** Online multiple testing với e-values (Xu & Ramdas 2024).
- **Lợi ích tiềm năng:** Tự động phân bổ.
- **Trường hợp có thể thất bại:** Phức tạp.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D32.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I29. Cải tiến chính sách an toàn (control)

- **Vấn đề:** Cập nhật bộ điều khiển có thể làm tệ hơn.
- **Scientific motivation:** HCPI/Seldonian.
- **Mathematical intuition:** G là chính sách mặc định; F là điều chỉnh cục bộ.
- **Cơ chế:** Chuyển EGC sang RL offline.
- **Khác biệt với prior art:** HCPI.
- **Lợi ích tiềm năng:** Mở rộng phạm vi.
- **Trường hợp có thể thất bại:** Ngoài phạm vi tabular.
- **Khả năng triển khai:** Thấp.
- **Phương pháp kiểm chứng:** Ngoài phạm vi V2.
- **Chi phí:** Cao.
- **Tiềm năng đóng góp:** Trung bình.

### I30. Chọn lọc dòng vô tính + dung nạp (miễn dịch)

- **Vấn đề:** Khối nhiễu được chọn nhầm.
- **Scientific motivation:** Hệ miễn dịch loại bỏ tế bào phản ứng với 'bản thân' (negative selection).
- **Mathematical intuition:** Khối phản ứng với dữ liệu hoán vị = khối nhiễu → loại trước khi xếp hạng.
- **Cơ chế:** Sàng lọc bằng dữ liệu hoán vị trên S.
- **Khác biệt với prior art:** Permutation importance, knockoffs.
- **Lợi ích tiềm năng:** Giảm ứng viên giả.
- **Trường hợp có thể thất bại:** Tốn gấp đôi.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D24.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Thấp.

### I37. Quên có chọn lọc: nén bộ nhớ sau hợp nhất

- **Vấn đề:** Bộ nhớ tăng tuyến tính theo n.
- **Scientific motivation:** Sau hợp nhất, ký ức hồi hải mã suy giảm.
- **Mathematical intuition:** Điểm có phần dư nhỏ sau G có thể bỏ khỏi ngữ cảnh.
- **Cơ chế:** Lọc ngữ cảnh theo |y − G|.
- **Khác biệt với prior art:** Coreset.
- **Lợi ích tiềm năng:** Giảm chi phí.
- **Trường hợp có thể thất bại:** Bỏ nhầm điểm hiếm.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D18.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I39. Bộ nhớ Hopfield/fast-weights

- **Vấn đề:** Bộ nhớ kernel không học được.
- **Scientific motivation:** Mạng Hopfield hiện đại ≈ attention ≈ kernel smoother.
- **Mathematical intuition:** Thay kernel cố định bằng attention học được.
- **Cơ chế:** F = attention trên ngữ cảnh.
- **Khác biệt với prior art:** TabR (Gorishniy et al. 2024) [R103].
- **Lợi ích tiềm năng:** Bộ nhớ mạnh hơn.
- **Trường hợp có thể thất bại:** Cần huấn luyện → rò rỉ S.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.

### I41. Hợp nhất đa thang thời gian

- **Vấn đề:** Hai hệ có thể không đủ.
- **Scientific motivation:** Synaptic tagging; nhiều tầng hợp nhất.
- **Mathematical intuition:** Cổng α khác nhau cho từng tầng.
- **Cơ chế:** Chuỗi EGC.
- **Khác biệt với prior art:** —
- **Lợi ích tiềm năng:** Tổng quát hóa.
- **Trường hợp có thể thất bại:** Phức tạp.
- **Khả năng triển khai:** Thấp.
- **Phương pháp kiểm chứng:** Backlog.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Thấp.

### I49. Khối ràng buộc thứ nguyên (vật lý)

- **Vấn đề:** Dữ liệu khoa học có đơn vị.
- **Scientific motivation:** Phân tích thứ nguyên; AI Feynman.
- **Mathematical intuition:** Chỉ đề xuất khối đồng nhất về thứ nguyên.
- **Cơ chế:** Lọc thư viện theo đơn vị cột.
- **Khác biệt với prior art:** AI Feynman.
- **Lợi ích tiềm năng:** Khám phá phương trình.
- **Trường hợp có thể thất bại:** Cần metadata đơn vị.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D24.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

## Hướng E — Hybrid adaptive

### I01. EGC – Evidence-Gated Consolidation (thuật toán được chọn)

- **Vấn đề:** Học máy dạng bảng hiện đại tách thành hai cực: bộ nhớ phi tham số/in-context (TFM, kNN, kernel) dự đoán mạnh trong vùng dữ liệu nhưng không có cấu trúc tường minh và ngoại suy kém; mô hình cấu trúc (cộng tính, ký hiệu) ngoại suy và giải thích được nhưng dễ sai khi cấu trúc giả. Chưa có cơ chế nguyên tắc quyết định khi nào một quy luật được 'chuyển' từ bộ nhớ sang cấu trúc.
- **Scientific motivation:** Lý thuyết Go-CLS (Sun et al. 2023): chỉ những ký ức dự đoán được mới nên được hợp nhất vào vỏ não; hợp nhất mọi thứ làm overfit nhiễu. Học máy có thể dùng kiểm định anytime-valid làm 'tín hiệu khả năng dự đoán' thay cho cổng do não học.
- **Mathematical intuition:** Dự đoán hệ kép u = G + W(y−G). Hợp nhất khối h thay đổi dự đoán Δ = h − W h(X_ctx): chỉ phần của h mà bộ nhớ CHƯA biểu diễn được mới có giá trị. E-process trên V đo chính phần đó và kiểm soát sai lầm loại I của mọi quyết định hợp nhất.
- **Cơ chế:** Bộ nhớ F (kernel ridge hoặc TFM) trên phần dư của G; engine đề xuất cross-fitting trung thực trên S xếp hạng khối theo SNR của gain hệ kép (pha trộn gain của G đứng riêng, β); engine chứng nhận ECL trên V so với hệ chỉ-bộ-nhớ; cổng mới lạ làm mờ bộ nhớ ngoài vùng quen thuộc.
- **Khác biệt với prior art:** PFN-Boost/LLM-Boost cộng TFM và cây không có chứng nhận và không dùng 'phần bộ nhớ chưa biểu diễn'; TFM-Retouche sửa đầu vào TFM và lùi về TFM gốc theo validation; Go-CLS là mô hình khoa học thần kinh tuyến tính, không phải thuật toán học máy; ECL-v1 chứng nhận so với hằng số, không có bộ nhớ.
- **Lợi ích tiềm năng:** Bảo đảm không tệ hơn hệ chỉ-bộ-nhớ (xác suất ≥ 1−α); tự động tắt hợp nhất khi dữ liệu nhiễu; lõi G giải thích được và ngoại suy tốt hơn bộ nhớ.
- **Trường hợp có thể thất bại:** Khi bộ nhớ yếu (n nhỏ, d lớn), mốc so sánh yếu nên bảo đảm ít giá trị; chi phí O(n²) của bộ nhớ kernel; thư viện khối thiếu.
- **Khả năng triển khai:** Cao – prototype chạy trên CPU (≈ 3–10 s ở n ≤ 2000).
- **Phương pháp kiểm chứng:** J1.2–J1.7, J2.1–J2.4, J3.2, J3.6.
- **Chi phí:** Thấp (kernel) đến trung bình (TFM, GPU).
- **Tiềm năng đóng góp:** Cao: một nguyên lý chung 'bộ nhớ + cấu trúc + bằng chứng' nối học in-context với học cấu trúc.

### I05. Học chương trình do LLM đề xuất qua cổng chứng nhận

- **Vấn đề:** LLM sinh đặc trưng/chương trình (CAAFE, LLM-FE, FunSearch) chọn theo điểm validation lặp đi lặp lại → overfit vào validation.
- **Scientific motivation:** Bertran–Roth–Wu 2026: độ dài mô tả của quá trình tìm kiếm giải thích vì sao overfit ít xảy ra; e-process cho bảo đảm trực tiếp hơn.
- **Mathematical intuition:** Mỗi chương trình là một khối; cổng EGC đo phần chưa được bộ nhớ biểu diễn.
- **Cơ chế:** LLM chỉ thấy S (và tên cột); khối được thêm vào thư viện; chứng nhận như mọi khối.
- **Khác biệt với prior art:** CAAFE giữ thay đổi khi CV tốt hơn; Statsformer dùng OOF để trọng số hóa prior LLM; kiểm định selective-inference cho AFE (Matsukawa et al. 2024) cho mô hình tuyến tính.
- **Lợi ích tiềm năng:** Đưa tri thức ngữ nghĩa vào an toàn.
- **Trường hợp có thể thất bại:** LLM có thể đã 'thấy' bộ dữ liệu công khai (rò rỉ kiến thức).
- **Khả năng triển khai:** Trung bình (API).
- **Phương pháp kiểm chứng:** J2.5.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Cao nếu J2.5 thành công.

### I07. Học liên tục có cổng bằng chứng

- **Vấn đề:** Catastrophic forgetting; mô hình cũ bị ghi đè.
- **Scientific motivation:** CLS ra đời để giải thích tránh can nhiễu; hợp nhất chậm và có chọn lọc.
- **Mathematical intuition:** G chỉ đổi khi được chứng nhận trên dữ liệu mới VÀ không hại nhiệm vụ cũ (kiểm định đồng thời).
- **Cơ chế:** Hai e-process (mới/cũ) kết hợp bằng min hoặc Bonferroni.
- **Khác biệt với prior art:** EWC (Kirkpatrick et al. 2017) [R102] dùng phạt tham số, không có bảo đảm thống kê.
- **Lợi ích tiềm năng:** Không quên có bảo đảm.
- **Trường hợp có thể thất bại:** Cần giữ mẫu nhiệm vụ cũ.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D25.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Cao.

### I14. Ngân sách độ dài mô tả cho tìm kiếm của agent

- **Vấn đề:** Agent nghiên cứu ML lặp hàng trăm thử nghiệm trên cùng validation.
- **Scientific motivation:** Bertran–Roth–Wu 2026 nối overfit với số bit thông tin rút từ validation.
- **Mathematical intuition:** E-process đếm 'bit bằng chứng' đã tiêu; độ dài mô tả đếm 'bit tìm kiếm'.
- **Cơ chế:** Giao thức reuse của ECL (mức α/(A·L^a)) như ngân sách mô tả.
- **Khác biệt với prior art:** Ladder (Blum & Hardt 2015), reusable holdout.
- **Lợi ích tiềm năng:** Cầu nối với tự động hóa nghiên cứu.
- **Trường hợp có thể thất bại:** Bảo đảm bảo thủ.
- **Khả năng triển khai:** Cao (lý thuyết + mô phỏng).
- **Phương pháp kiểm chứng:** Backlog D29.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình–cao.

### I35. Chưng cất TFM thành cấu trúc có chứng nhận

- **Vấn đề:** TFM là hộp đen.
- **Scientific motivation:** Lõi G của EGC-TFM là phần giải thích được của dự đoán.
- **Mathematical intuition:** Tỉ lệ phương sai dự đoán do G giải thích = độ 'giải thích được'.
- **Cơ chế:** Báo cáo G + lesion.
- **Khác biệt với prior art:** Surrogate/distillation không có bảo đảm.
- **Lợi ích tiềm năng:** Giải thích có kiểm soát sai.
- **Trường hợp có thể thất bại:** G nhỏ khi TFM đã tốt.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** J2.7.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I40. Hợp nhất metric: G định hình kernel của F

- **Vấn đề:** Kernel isotropic bỏ qua cấu trúc đã học.
- **Scientific motivation:** RFM/AGOP: gradient của dự đoán định hình metric.
- **Mathematical intuition:** Sau hợp nhất, dùng gradient của G làm metric cho bộ nhớ.
- **Cơ chế:** Mahalanobis với ma trận từ G.
- **Khác biệt với prior art:** RFM (Radhakrishnan et al.).
- **Lợi ích tiềm năng:** Bộ nhớ thích nghi.
- **Trường hợp có thể thất bại:** Vòng phản hồi có thể khuếch đại sai.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D21.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I42. Giải hợp nhất khi bằng chứng đảo chiều (drift)

- **Vấn đề:** Quy luật cũ sai khi thế giới đổi.
- **Scientific motivation:** E-process tiếp tục chạy trên dữ liệu mới.
- **Mathematical intuition:** Kiểm định H0 ngược: khối không còn hữu ích.
- **Cơ chế:** E-process giám sát; loại khối khi bị bác bỏ.
- **Khác biệt với prior art:** Drift detection.
- **Lợi ích tiềm năng:** Thích nghi.
- **Trường hợp có thể thất bại:** Power.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog D25.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I46. Bộ nhớ như máy dò tương tác

- **Vấn đề:** Tìm tương tác bậc cao tốn kém.
- **Scientific motivation:** Phần dư bộ nhớ chứa tín hiệu chưa hợp nhất.
- **Mathematical intuition:** Đo gradient của F để gợi ý cặp đặc trưng cho khối PAIR.
- **Cơ chế:** Thay chọn cặp theo SHAPE bằng theo F.
- **Khác biệt với prior art:** —
- **Lợi ích tiềm năng:** Thư viện PAIR tốt hơn.
- **Trường hợp có thể thất bại:** F nhiễu.
- **Khả năng triển khai:** Cao.
- **Phương pháp kiểm chứng:** Backlog D23.
- **Chi phí:** Thấp.
- **Tiềm năng đóng góp:** Trung bình.

### I47. Dữ liệu rất nhỏ: TFM + prior LLM qua cổng

- **Vấn đề:** n < 300: không đủ V.
- **Scientific motivation:** Statsformer kết hợp prior LLM với OOF.
- **Mathematical intuition:** Prior LLM làm khối; TFM làm bộ nhớ; cổng với α lớn hơn hoặc giao thức fresh.
- **Cơ chế:** Giao thức reuse.
- **Khác biệt với prior art:** Statsformer.
- **Lợi ích tiềm năng:** Mở rộng xuống n nhỏ.
- **Trường hợp có thể thất bại:** Power gần 0.
- **Khả năng triển khai:** Trung bình.
- **Phương pháp kiểm chứng:** Backlog.
- **Chi phí:** Trung bình.
- **Tiềm năng đóng góp:** Trung bình.
