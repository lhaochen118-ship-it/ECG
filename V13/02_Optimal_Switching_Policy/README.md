# V13.2 · Optimal Switching Policy — Hỏi thêm hay dừng, thay bao nhiêu?

**Trạng thái** · V12 đã chạy. V13 ở đây là kế hoạch xác nhận độc lập và sửa cách học. Đọc [hợp đồng](../../PROTOCOL.md), ECG_V12_Optimal_Switching_Policy.zip, REPORT_Optimal_Switching_VI.md, SPEC_Optimal_Switching_Policy.md, code/options.py, learn.py, online.py, sensitivity.py và score.py.

## 1. Quyết định nào đáng học?

Cố định hai mô hình F, C và luật lấy mẫu V11. Ba quyết định là có bắt đầu, khi nào dừng, và nếu dừng thì thay bao nhiêu. Giữ hai thành phần giống nhau mỗi lần muốn đo thành phần còn lại.

| Đối chứng V12 trên 6 bộ bổ sung, trần 64 | U | Nhãn | Bad | Harm × 10⁶ |
|---|---:|---:|---:|---:|
| V11 | 0,020593 | 18,89 | 0,0174% | 1,167 |
| SameStop | 0,023575 | 18,89 | 0,0230% | 1,806 |
| SameGate | 0,026147 | 17,00 | 0,0242% | 1,930 |
| Joint | 0,025941 | 18,26 | 0,0444% | 2,607 |
| SameGate nửa ngân sách rủi ro, thăm dò | 0,023322 | 17,00 | 0,0124% | 0,605 |

SameGate trừ SameStop bằng 0,002571, CI mô tả [0,001135, 0,004151]. Joint giảm 0,000205 so với SameGate. Ở trần 24, Joint và SameStop gần như bằng nhau. Khả năng chọn thời điểm đáng nghiên cứu nhất khi còn nhiều lần được phép chờ. Không mặc định học lại gate sẽ có lợi. Với ExtraTrees, Harm × 10⁶ của V11, Joint và SameGate nửa ngân sách lần lượt là 1,392, 3,188 và 1,052. Nửa ngân sách được chọn sau khi xem kết quả. Không gọi đây là xác nhận độc lập.

## 2. Cách hiểu quyết định ngẫu nhiên

Tại mốc t, $\widehat M$ dự đoán tổng D còn lại. Nếu chuyển với tỷ lệ s thì giá trị dự báo là $f(s)=s[\widehat M+(1-s)Q]/n$. Cho xác suất chuyển p, giá trị dự báo là $pf(s)$. Rút đúng một đồng xu chung cho cả lô, trượt thì giữ F. Thay luôn với tỷ lệ ps làm tăng dự báo thêm $p(1-p)s^2 Q/n$ nhưng có chi phí chứng nhận khác. Không tự động thay đồng xu bằng giá trị trung bình.

Theo ký hiệu [PROTOCOL](../../PROTOCOL.md), tại t>0 đặt $\epsilon=10^{-10}$ và

$$\kappa(0)=0,\quad
\kappa(s)=e^{-a-L(1-s)Q+\epsilon}\max\{1/\alpha,\ s/(en\beta L)\}\quad(s>0).$$

Nếu pκ≤1, khi có chuyển bất lợi thì $D\le-(1-s)Q$, và $W(D)\ge\exp(a-LD)$. Suy ra $p\,1_{\{G(s)\le0\}}\le\alpha W(D)$ với s dương. Đặt $z=-D-(1-s)Q$ rồi dùng $ze^{-Lz}\le 1/(eL)$ trên z≥0 để có $p(-G(s))_+\le\beta W(D)$. Lấy kỳ vọng khi dừng bị chặn. Chỉ hạch toán phí trong U.

**Bài toán tối ưu cuối.** Trên s dương, κ là max của hai hàm lồi, còn f lõm. Giữ điểm 0 riêng rồi áp Jensen có điều kiện trên phần dương. Một tỷ lệ dương và một đồng xu đủ cho tối ưu trong lớp ràng buộc này. Nếu f≤0 thì giữ, nếu f>0 thì $p=\min(1,1/\kappa)$. Không tuyên bố đây là tối ưu trên tất cả thủ tục thỏa rủi ro.

Với $A=\widehat M+Q>0$, Q>0, $r=LQ$, gọi $s_0$ là mức lớn nhất trong [0,1] có κ≤1. Đặt

$$u=\frac{2A}{2Q+rA+\sqrt{(2Q)^2+(rA)^2}},\qquad K_0=en\beta L/\alpha,$$
$$s^*=\min\{1,A/(2Q),\max(s_0,\min(u,K_0))\}.$$

Kiểm bằng quét lưới dày cộng các điểm chuyển nhánh. Nếu Q=0 thì F=C trên phần còn lại, đặt M=0 và giữ. Nhân cả α, β với δ trong (0,1] tương đương dịch a thêm log δ đúng một lần. δ=0,5 không phải giảm một nửa số nhãn.

## 3. V13 cần sửa điểm nào?

Ở các mốc $t_j\in\{4,8,12,16,24,32,48,64\}$ gọi $B_j$ là giá trị dừng tối ưu trước khi trừ phí đã trả. Với trần 24, kết thúc tại 24. Nếu biết đúng luật có điều kiện,

$$V_J=B_J,\quad V_j=\max\{B_j,\mathbb E[V_{j+1}\mid\mathcal F_j]-c(t_{j+1}-t_j)/n\}.$$

Phí đã mua là chi phí chìm, không trừ lại. Ví dụ từ 16 tới 24 tốn 0,001875. Nếu giá trị dừng là 0,004 và kỳ vọng mốc sau là 0,005 thì dừng. Nếu kỳ vọng là 0,007 thì tiếp tục. Giá trị tương lai thực không được dùng lúc triển khai.

V12 học trên sáu bộ lịch sử, một phần mục tiêu tiếp tục dùng dự báo trong mẫu. V13 cần tách theo **bộ dữ liệu** để phát hiện sai lệch. Không chia ngẫu nhiên các đường từ cùng một lô sang hai fold.

### P0 · SameGate tách chéo

~~~text
Khóa gate V11 và mọi luật lấy mẫu, lịch mốc, giá
Để riêng toàn bộ panel đánh giá, kể cả nhãn của lô ngẫu nhiên
Với từng bộ h trong 6 bộ calibration
    Chỉ dùng 5 bộ còn lại để học một chính sách về sau
    Trong 5 bộ, tạo dự đoán M ngoài fold theo bộ khi tạo mục tiêu
    Trên h, chạy chính sách này từ từng mốc j+1 đến khi dừng
    Dùng M ngoài fold để chọn hành động dừng ở j
    Tính reward dừng thật trên h bằng cách tích phân đồng xu
    Nhãn học lợi thế = reward khi tiếp tục trừ phí tăng thêm trừ reward dừng
Gộp 6 phần ngoài fold để học lợi thế theo từng mốc
Fit M cuối trên 6 bộ. Khóa pipeline, kiểm tra API và chạy panel khác
~~~

Khi tạo rollout cho h, mọi bước fit phía sau, chọn ngưỡng và chuẩn hóa phải loại h. Ghi danh sách bộ học vào từng checkpoint. Chính sách phục vụ rollout có thể là bản V12 fit trong 5 bộ, ghi rõ xấp xỉ đó. Không dùng các dự đoán tương lai đã huấn luyện có h để xây nhãn cho h. Trên tập học, phí tăng thêm là c nhân tổng số lượt thực từ j đến khi dừng chia n, không trừ từng đoạn rồi trừ lại toàn phần.

### P1 · Giảm chuyển khi ước lượng thiếu ổn định

So δ=1 và 0,5 theo hai thí nghiệm. Đầu tiên giữ toàn bộ thời điểm giống nhau và chỉ thay hành động. Sau đó học lại dừng riêng cho mỗi δ. Báo chênh giữa hai thí nghiệm để tách hiệu ứng hành động và thời điểm. Với dự báo lợi thế $\widehat A_j$, thử tiếp tục khi $\widehat A_j>\lambda\widehat\sigma_j$, độ phân tán lấy từ các mô hình bỏ từng bộ lịch sử. Chọn λ trong {0, 0.5, 1} trên calibration. Độ phân tán này là heuristic, không phải khoảng tin cậy hợp lệ. Dừng muộn khi dự báo không chắc cũng có thể làm mất tiền. Báo số ca dừng quá sớm.

**Mệnh đề cần bảo vệ.** Với p,s trong [0,1], hệ số góc của giá trị theo M là ps/n. Hiệu giá trị do chọn hành động bằng M dự báo thay vì M đúng bị chặn bởi $|\widehat M-M|/n$ vì độ chênh hai hệ số góc tối đa 1/n. Quyết định tiếp tục sai dấu mất tối đa $|\widehat A_j-A_j|$ nếu A dựa trên cùng chính sách về sau. Dùng phân rã theo lần đầu chọn khác và quy nạp. Không dùng oracle nhìn tương lai làm nhãn đánh giá chính.

## 4. Thực thi, đối chứng và nghiệm thu

- folds.py kiểm giao rỗng của tập huấn luyện và bộ giữ ngoài ở mọi mô hình con. rollout.py kiểm phí bằng đường luôn dừng tại 4, 24, 64. policy.py tích phân p khi chấm, API rút một lần. options.py đối chiếu ≥10.000 trạng thái, cả Q=0, A≤0, κ=1, s=K₀. Giá trị nghiệm không thấp hơn lưới quá 1e−9. Kiểm pκ≤1+1e−10 trong miền log.
- Với lô nhỏ, liệt kê mọi thứ tự có thể và so Bellman với mọi quy tắc dừng của cây nhỏ, cùng luật nhãn hữu hạn. Gỡ nhãn ở phần chưa hỏi phải không đổi hành động. SameStop khớp mốc theo đường, SameGate khớp mở lô, nửa ngân sách giữ đúng pκ theo ngân sách mới.
- So V11, SameStop, SameGate cũ, SameGate tách chéo, hai phiên bản δ, Joint, quyết định tất định, full-only, giữ nguyên, luật ngưỡng học cùng dữ liệu. Chính là SameGate tách chéo trừ SameStop có cùng bộ dự báo hành động, trần 64, giá 0,03. Báo riêng so với SameGate V12 để đánh giá tách chéo. Đừng dùng cùng tên cho hai SameStop khác nhau.
- Theo dõi Credit default và Heart, cả hai từng âm. Tên nguồn Heart chưa rõ, tái phân tích có và không có bộ đó. Kiểm peer, up và ExtraTrees. Nếu U tăng nhưng Harm xấu đi, vẽ đường đánh đổi theo δ. Nếu chỉ cải thiện ở trần 64, trình bày hiệu ứng phụ thuộc ngân sách.

**Lệnh giao việc cho chat mới** — Tái tạo một bảng V12 từ dự đoán cũ, xây folds và rollout P0. Xác minh không có dữ liệu của bộ giữ ngoài trong bất cứ bước fit nào. Tiếp tục P1 với hai thí nghiệm tách biệt. Không đổi lấy mẫu, không thêm ứng viên thứ ba.
