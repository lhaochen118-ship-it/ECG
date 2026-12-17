# V13 · Đặc tả thực thi nhánh Multi-model Generalization

Đọc cùng paper/paper.tex, phương trình (1), (2) và chứng minh ở trang 2–3. Mọi ký hiệu dưới đây dùng cùng quy ước. Mã chạy trên CPU. Hai bảng nguồn gốc DESIGN.md và VALIDATION.md được chốt nội bộ theo hai giai đoạn. Không coi chúng là đăng ký trước bên thứ ba.

## Phạm vi và giao diện

- F có kích thước [128, số lớp], C có kích thước [K, 128, số lớp]. Các hàng cùng thứ tự hồ sơ, cùng thứ tự lớp, không âm, hữu hạn và tổng bằng 1 với dung sai 1e−10. Dùng float64. Mỗi lô giữ nguyên các dự đoán, hàm lấy mẫu, hệ số, prior, chính sách và giá trước khi nhìn nhãn.
- api.audit(F, C, query, rng, model, kind, arm, boundary) nhận hàm query(i) trả chỉ số lớp nguyên. Cấp bộ sinh NumPy độc lập cho lô mới. model thuộc ET, RF, LR. kind thuộc peer, up. arm thuộc full, anchor, mean. boundary là cờ tăng tới biên. Kết quả gồm queried, weights, keep, surplus và gap. Trả dự đoán keep × F + tổng weights[k] × C[k] chỉ cho các hàng ngoài queried. Bộ lọc đóng cho keep=1, không đọc nhãn.
- Bài toán tối đa hóa L trong bài báo. Không tối ưu trực tiếp lợi ích thật. Ký hiệu H trong một số biến mã là tổng trọng số còn lại. Giá trị h của solve là L chưa chia n. surplus là L/n sau quyết định. gap là chênh tối ưu trước khi tăng đến biên, bằng 0 quy ước cho các đối chứng không tính chặn. Không lấy 0 đó làm chứng nhận tối ưu.
- Giao thức mặc định dùng α=0,01 và β=0,00005. Một quy trình được chọn trước cho mỗi lô. Không thử nhiều phân phối lấy mẫu rồi chọn kết quả tốt nhất bằng nhãn còn lại. Bảo đảm xác suất không phải xác suất có điều kiện đã chuyển.

## Mô-đun và thuật toán

| Tệp trong code | Trách nhiệm |
|---|---|
| pools.py, build.py, generate.py | Nạp dữ liệu, nhóm theo đặc trưng, tạo dự đoán với các tập huấn luyện cố định |
| decision.py, auditor.py, routes.py | Định nghĩa thừa kế, đặc trưng công khai, luật lấy mẫu và bộ lọc huấn luyện bằng bảng hiệu chuẩn cũ |
| solve.py | state, radial, mesh, solve, evaluate |
| run.py | Kế hoạch lô, kiểm định và chấm điểm các đối chứng chính |
| retry.py | Điều chỉnh trọng số mẫu, thêm kênh trung bình, mở rộng tới biên |
| api.py | Một lô, chỉ nhận nhãn qua callback. Tách khỏi mã đánh giá |
| validate.py | Tải, kiểm tra nguồn và chạy sáu bộ bổ sung |
| extra.py | So các cách tìm kiếm khi dùng cùng kênh trung bình và cùng nhãn |
| check.py, stats.py | Kiểm thử, thống kê theo cặp, bootstrap |

~~~text
Chọn arm và boundary trước lô
Kiểm tra F,C và sự tương thích lớp
Tính khóa và giá trị dự báo từ F, mean(C), model, kind
Nếu giá trị <= 0 thì giữ F
Đặt bank = C hoặc [mean(C)] hoặc [mean(C), C]
Tính q, offset, trọng số mẫu, stake, prior từ dự đoán
Với anchor, đặt prior = [1/2, 1/(2K), ...] và dùng công thức trang 5
Lấy 24 chỉ số nhỏ nhất theo Exp(1)/w, không lặp
Chỉ đọc nhãn tại các chỉ số đó
Dùng tổng hậu tố và Gram của phần còn lại để lập a,z,B,Q
Khởi tạo nghiệm tốt nhất bằng các hướng từ trung bình tới từng đỉnh
Khởi tạo u đều và chặn trên +∞
Lặp tối đa 80 lần cho Full hoặc 100 lần cho API và retry
    Tối ưu s trên [0,1] dọc theo u, cập nhật nghiệm tốt nhất
    Tính siêu gradient tại su, lấy chặn trên nhỏ nhất từng gặp
    Dừng nếu mọi chênh dưới 1e−7 theo tổng lô
    Cập nhật u bằng bước mũ và chuẩn hóa, giữ u dương
Nếu L tốt nhất <= 1e−9 thì giữ nguyên
Nếu boundary thì tìm s lớn nhất còn L >= 0 và lùi nhẹ
Kiểm tra lại L, bỏ quyết định nếu âm hoặc không hữu hạn
Phân bổ đều trọng số của kênh mean vào K ứng viên gốc
Trả quyết định và danh sách hồ sơ đã mua nhãn
Chỉ bộ chấm điểm ngoại tuyến được phép xem các nhãn còn lại
~~~

## Nghĩa vụ chứng minh

1. Khai triển nửa Brier cho mọi x, kể cả trọng số incumbent dương. Kiểm tra hệ số 1/2 ở cả q và B.
2. Tại tổng đúng đang dịch chuyển, chứng minh mẫu số bằng kỳ vọng có điều kiện của tử. Xác minh A dương và A+D dương trước phép lấy log. Trộn bằng prior cố định.
3. Dùng AM–GM rồi Hölder với p=t/(t+1) để có cùng một chặn cho mọi x khác 0. Không áp dụng bất đẳng thức riêng từng x rồi tự chọn x.
4. Chứng minh hai nhánh của L khống chế lần lượt xác suất và kỳ vọng phần thiếu hụt. Trường hợp x=0 xử lý trực tiếp. Chỉ dùng dừng tùy chọn với lịch sử quan sát và thời điểm bị chặn.
5. Chứng minh tính lõm của S và S mũ 1/p trên miền không âm, giao hai miền dưới đồ thị, dùng B nửa xác định dương. Siêu gradient cho chặn trên, không suy ra tốc độ hội tụ.
6. Khi nhân bản kênh, giữ nguyên luật lấy mẫu, stake và tổng prior. Chia khối lượng tỷ lệ prior để đạt đẳng thức Hölder. Không áp dụng kết luận này khi đặt lại prior đều.
7. Mở rộng trên tia dùng tính lồi của tập L không âm. Chứng minh vẫn an toàn nhưng không chuyển chặn tối ưu của nghiệm gốc cho nghiệm mở rộng.

## Giao thức tái lập

Sáu bộ hiệu chuẩn cũ trong CAL. Chỉ dùng 32 bộ phát triển và 6 bộ bổ sung để báo cáo. Hạt giống bằng 20271217 + 1000 × chỉ số bộ + chỉ số chia, cộng 1111 cho nhóm ngang sức, 404 cho lô ngẫu nhiên và 8391 cho đồng hồ. Mốc này là số nguyên làm seed. Chia dữ liệu theo nhóm trước khi huấn luyện. Sử dụng nhóm có vector đặc trưng trùng nhau theo mã nạp dữ liệu. Không cam kết tách theo cá nhân nếu bộ nguồn thiếu mã định danh. Loại cột lwg khỏi Mroz và hàng thiếu vote khỏi Chile. Hai bộ chuỗi được gộp và chia lại.

K=3 dùng 5 phép chia × 32 lượt. K=3,5,10,20,50,100 dùng chung 2 phép chia đầu × 8 lượt cho lô bất đồng cao. Lô ngẫu nhiên chỉ dùng K=3,100. R=8 ở K=3 là tập con, không cộng dồn. Bộ lọc có thể đổi theo K. Lô bất đồng cao dùng trung bình khoảng cách bình phương của 9 cặp mô hình cơ sở. Mỗi phép so sánh tính trung bình trong từng bộ trước khi tính hiệu hai phương án. Bootstrap 50.000 lần theo bộ, seed 437. Kiểm định dấu hai phía bỏ chênh tuyệt đối ≤1e−10.

| Mã arm | Ý nghĩa |
|---|---|
| Full, Grid, Vertex, Uniform, Greedy | Cùng thiết kế. Lần lượt tìm liên tục, lưới, đỉnh, hướng đều, greedy 20 vòng |
| SingleMean, 0_Mean | Kiểm định riêng trung bình |
| RawGreedy | Greedy không bảo vệ, chỉ dùng để thấy đánh đổi rủi ro |
| 1_Mean, 1_Bank | Dùng trọng số chung có tính cả trung bình. Chỉ giám sát trung bình hoặc chỉ giám sát các ứng viên |
| 0.5_Plus0.5 | Tỷ lệ sàn thiết kế 0,5 và prior trung bình 0,5 |
| AGrid, AOnly | Trên cùng thiết kế có trung bình, chỉ xét lưới hoặc hướng kênh trung bình |
| Hậu tố Max | Tăng tới biên sau bước tối ưu. So với đối chứng cũng có Max |

## Điều kiện nghiệm thu

| Kiểm thử | PASS | Xử lý nếu vi phạm |
|---|---|---|
| T01 dữ liệu và mã | Khớp manifest và hai lock, tái tạo được nhóm tách | Dừng chạy, đối chiếu mã băm và trùng nhóm |
| T02 đầu vào | Từ chối sai simplex, bộ lọc đóng không gọi nhãn | Chặn API |
| T03 quan sát | Đúng 24 chỉ số khác nhau khi mở, tái chạy chỉ cấp nhãn đã mua có cùng trọng số | Chặn kết quả do nguy cơ lộ nhãn |
| T04 đại số | Brier trực tiếp và công thức sai khác dưới 1e−7 trong kiểm thử API | Kiểm tra mask, dấu và hệ số |
| T05 bằng chứng | Liệt kê 12 thứ tự hai bước có kỳ vọng từng vốn bằng 1 trong 1e−14 | Kiểm tra xác suất có điều kiện |
| T06 rủi ro | Bất đẳng thức từng đường chạy của retry đúng đến 1e−9 | Dừng công bố, lưu trường hợp phản ví dụ |
| T07 tối ưu | L liên tục ≥ lưới trừ 1e−9, không có nghiệm tham chiếu khả thi vượt chặn quá 2e−7 | Kiểm tra điểm gãy, khối lượng 0, log và đạo hàm |
| T08 nhân bản | 100 điểm cùng giá trị trong 1e−12, hai nghiệm tối ưu lệch dưới 1e−6 | Kiểm tra phân bổ prior |
| T09 kết quả độc lập | extra và retry lệch dưới 2e−6 mỗi ô, sáu bảng khớp rtol và atol 1e−9 | So phiên bản, seed và luồng CPU |
| T10 suy luận | Chỉ tuyên bố lợi thế trong giao thức nếu cận dưới chênh dương và nêu số bộ thắng | Nếu yếu, giữ để nghiên cứu, không tự gắn nhãn thất bại |

Kết quả thực tế ở logs/check.log, logs/extra.log và logs/replay.log. Kiểm tra rủi ro thực nghiệm hỗ trợ rà lỗi triển khai. Chứng minh toán học mới là cơ sở của bảo đảm. Chưa có chứng nhận sai số dấu phẩy động bằng số học khoảng.
