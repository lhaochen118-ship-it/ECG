# Hai kết quả toán học và phạm vi áp dụng

## 1. Phân bổ xác suất cho hai lần hỏi cuối

Cố định tiền tố 22 nhãn đã tới được trần 24. Lịch kiểm không có mốc ở 23. Chia 106 chỉ số còn lại theo thứ tự gốc thành 53 nhóm hai phần tử. Luật gốc rút một cặp có thứ tự. Chỉ mở cặp **nhóm** của hai chỉ số này. Mọi cặp chỉ số khác nhau trong khối tạo thành một không gian hữu hạn có phân phối tham chiếu qᵢⱼ đã chuẩn hóa. Cặp đường chéo có khối lượng 0. Chọn khối bằng đúng luật gốc bảo toàn xác suất tổng của khối.

Với nhãn đầu y và nhãn sau z, đặt cᵢᵧⱼ𝓏=qᵢⱼ exp(mᵢᵧⱼ𝓏). Biên m dùng vốn gốc sau khi giả định hai nhãn. Biến quyết định là aᵢ cho lần đầu và xᵢᵧⱼ cho cả đường đi sau khi đã quan sát y. Các ràng buộc là

$$\sum_i a_i=1,\quad \sum_j x_{iyj}=a_i\quad\forall i,y,\qquad 0.05 q_{ij}\le x_{iyj}\le4q_{ij}.$$

Sau khi rút i và thấy y, rút j theo xᵢᵧⱼ/aᵢ. Điều kiện chung aᵢ ngăn chính sách nhìn trước lớp đầu. Hai lớp thực tế là cố định, phân phối dự báo chỉ phục vụ tối ưu. Dùng hiệu chỉnh qᵢⱼ/xᵢᵧⱼ đúng một lần vào cuối khối. Tổng theo x khôi phục kỳ vọng theo q với mọi cách gán nhãn thật. Lấy tiếp kỳ vọng theo khối khôi phục kỳ vọng vốn gốc tại tổng thật. Không kiểm ở giữa khối, không khẳng định vốn là martingale tại lần 23 sau khi lộ khối.

Đồng xu cuối cho khối lượng chuyển min(x,c). PairSafe áp thêm xᵢᵧⱼ ≥ max_z min(qᵢⱼ,cᵢᵧⱼ𝓏). Phương án x=q luôn khả thi. Như vậy xác suất chuyển tại mỗi lá không giảm với bất cứ nhãn thật nào. Khi tổng tăng, phần tăng bằng tổng khối lượng vượt q, ngoài khả năng mô phỏng bằng đồng xu tại cùng cặp. Tỷ lệ pha có thể giảm, G có thể âm. Bảo vệ xác suất không phải bảo vệ U. Hai chặn rủi ro vẫn theo lập luận vốn trong lượt 13.

**Cách giải chính xác trên khối.** Cho aᵢ cố định. Tại mỗi (i,y), phân bổ x từ sàn cho các hàm lõm tuyến tính từng khúc hⱼ(x)=∑z rⱼ(z) min(x,cᵢᵧⱼ𝓏). Trên mỗi đoạn, độ dốc là khối lượng lớp còn trên ngưỡng. Xếp các đoạn giảm dần theo độ dốc, lấy tới khi đủ aᵢ. Nếu còn đoạn tốt hơn chưa dùng, đổi một phần khối lượng sang đó không làm giảm mục tiêu. Vì độ dốc không tăng ở từng j, cách xếp này tôn trọng thứ tự đoạn trong mỗi j. Giá trị tối ưu Vᵢᵧ(aᵢ) do đó lõm tuyến tính từng khúc.

Lấy giao các miền aᵢ khả thi qua y. Cộng các độ dốc theo trọng số rᵢ(y) trên hợp các điểm gãy, thu được Vᵢ. Áp dụng cùng lập luận phân bổ ở nút gốc rồi truy ngược. Mọi nghiệm của bài toán ban đầu bị chặn trên bởi tổng các Vᵢ và chính sách truy ngược đạt đúng giá trị này. Đây là tối ưu xác suất chuyển dự báo trong khối với dự báo tích, chưa phải tối ưu toàn bộ 106×105 cặp hay tối ưu U. Phép lặp quy nạp dùng được trên cây hữu hạn nếu các ràng buộc chỉ liên hệ các con qua khối lượng nút cha. Số nút có thể tăng theo hàm mũ.

Kiểm 192 bài n từ 4 đến 7, 2–4 lớp, cả hai loại ràng buộc, so scipy.optimize.linprog. Sai khác lớn nhất 1,55×10⁻¹⁰. Kiểm trực tiếp 174 biên bằng hàm V12, sai khác 5,51×10⁻¹⁴. Mỗi dòng ghép cặp tích phân toàn bộ khối và đồng xu. Các khối là mẫu Monte Carlo. PairFree có xác suất chuyển tăng nhưng thua về U ở 59/60 bộ. Kiểm LP và biên xác nhận đây là đánh đổi đáng khảo sát. Giữ biến thể để thử mục tiêu có trọng số giá trị.

## 2. Phân bổ theo phản hồi chọn lọc

Mỗi lượt đặt uᵢ>−min dᵢ. Khi pᵢ dương trên tập còn lại, vốn tại tổng thật có nhân tử

$$Z_I=\frac{u_I+d_I}{p_I(\sum_i u_i +D)},\qquad D=\sum_i d_i.$$

Điều kiện theo tiền tố cho E Z=1 bằng triệt tiêu pᵢ. Mỗi cặp (p,u) được khóa trước khi hỏi. Phản hồi chỉ thay đổi lượt tương lai. Khi tính lại vốn tại thời điểm dừng, cộng hậu tố d đã biết vào tổng u đã lưu của từng lượt. Vì vậy thay đổi thiết kế không sửa lịch sử. Hai giới hạn Bad và Harm theo lập luận ở [lượt 13](../round_13/analysis_notes.md).

Với mức pha tối thiểu l, biên hòa vốn ở phần còn lại là D=−(1−l)Q. Đánh giá mẫu số tại biên trước khi hỏi cho mẫu số công khai B=∑(uᵢ−(1−l)qᵢ)>0. Đặt gᵢ=exp Eᵣ log(uᵢ+dᵢ). Mục tiêu log cục bộ có phân rã

$$\sum_i p_i\log\frac{g_i}{p_i B}=\log\frac{\sum_i g_i}{B}-D_{KL}(p\Vert g/\sum_i g_i).$$

Tối đa hóa tỷ số trên lưới bằng nghiệm duy nhất của ∑ maxᵤ [gᵢ−λ(uᵢ−(1−l)qᵢ)]=0. Mỗi độ dốc âm nghiêm ngặt, hàm liên tục đổi dấu. Việc ghim nghiệm đầu lô, co về thiết kế cũ và cập nhật theo odds là xấp xỉ để hạn chế sai mô hình. Không áp dụng tối ưu cục bộ cho cả quỹ đạo. Với hai vector điểm chênh nhau theo chuẩn vô cùng tối đa ε, sai lệch tương tác trên cùng p và π không quá ε‖p−π‖₁ theo Hölder. Đây là cận có điều kiện, chưa xác định ε thực tế trên nhãn chưa mua.

## 3. Đối chiếu nghiên cứu trước

[Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) nghiên cứu chọn mẫu để đánh giá mô hình khi nhãn tốn chi phí. [Confidence sequences for sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html) là đối chiếu cho suy luận tuần tự trên tổng thể hữu hạn. Trọng tâm cần kiểm tra thêm là cách tính giá trị trên phần còn lại sau khi mua nhãn và phân bổ khối lượng chuyển dưới hai chặn. Chưa có căn cứ khẳng định mới cho riêng lấy mẫu thích nghi, ngẫu nhiên hóa, Dinkelbach hoặc tối ưu hàm lõm từng khúc.
