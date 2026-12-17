# V13.3 · Multi-model Generalization — Hồ sơ phiên bản đã chạy

**Điểm bắt đầu** · [Hợp đồng](../../PROTOCOL.md), [báo cáo V13](REPORT_V13_VI.md), [đặc tả gốc](SPEC_V13.md), [bản thảo và chứng minh](paper.tex). Muốn chạy lại cần ECG_V13_Multi_Model_Generalization.zip trong tài khoản gốc. Thư mục này lưu tri thức và mã đối chiếu toán học trong [bài kiểm tra chung](../../check_examples.py). Các tệp chạy đầy đủ, bảng hiệu chuẩn và dự đoán nằm trong ZIP, không mặc định có sẵn khi clone nhánh.

## 1. Tại sao tối ưu cả trọng số lẫn lượng thay thế?

V12 thử trung bình rồi nghiêng về từng đỉnh. Ví dụ K=3, các hướng này có hai thành phần bằng nhau trừ khi nằm ở đỉnh. Hướng (0,6, 0,3, 0,1) không nằm trên bất kỳ tia nào của lưới. Nếu mô hình thứ ba kém nhưng hai mô hình đầu bổ sung cho nhau, ta cần điều chỉnh cả ba trọng số. Đặt x=su trong đó tổng u bằng 1, s là mức thay thế. Khi s=0,4, x=(0,24, 0,12, 0,04) và giữ 60% F. Làm việc trực tiếp với x để tránh tích hai biến quyết định trong hàm mục tiêu.

## 2. Chứng nhận cho mọi x cùng lúc

Theo [PROTOCOL](../../PROTOCOL.md), sau t>0 nhãn đã có $a_k,z_k,Q_k,B$ và tổng chưa biết $D_k$. Gọi $\pi$ là **prior trên kênh bằng chứng**, khác với phân phối lấy mẫu ca ở V13.1. Chốt trước nhãn, $\pi_k>0$ và tổng bằng 1. Đặt

$$p=t/(t+1),\quad b_k=(\pi_ke^{a_k})^{1/(t+1)}z_k^p,\quad S(x)=\sum_k b_kx_k^p,\quad Z=x^\top z.$$

Từ AM–GM của $1+D_k/A_{jk}$ suy ra $W_k(D_k)\ge e^{a_k}(1+D_k/(tz_k))^{-t}$. Dùng Hölder với hai số mũ t+1 và (t+1)/t. Với $d=x^\top D$ và x khác 0,

$$W=\sum_k\pi_k W_k(D_k)\ge\frac{S(x)^{t+1}}{(Z+d/t)^t}.$$

Một vốn W dùng cho mọi x trên cùng đường. Không chạy K kiểm định mỗi cái dùng trọn α rồi chọn người thắng. Biên quan sát được trong đơn vị **tổng** là

$$
L(x)=(Q-tz)^\top x-x^\top Bx+
\min\{t\alpha^{1/t}S(x)^{1/p},(t+1)(n\beta)^{1/(t+1)}S(x)\}.
$$

Tên L ở đây là hàm mục tiêu V13.3, khác tổng nghịch đảo $L_k=1/z_k$. Gọi h là số hạng min. Khi đó $nG-L=d+tZ-h$. Nếu nG≤L, nhánh đầu cho $W\ge1/\alpha$. Mặt khác, với $u=Z+d/t>0$, cực đại $(h-tu)_+u^t$ là $(h/(t+1))^{t+1}$. Nhánh hai cho $(L/n-G)_+\le\beta W$. Vậy có thể chọn x sau khi xem nhãn rồi yêu cầu L≥0. L/n là mức có kiểm soát xác suất hụt, không phải lợi ích thật chắc chắn.

**Tính lõm.** S lõm. Chuẩn hóa hai vector khác 0 theo $f=S^{1/p}$. Vì S lõm, tổ hợp lồi của hai vector chuẩn hóa có S≥1. Chọn trọng số tỷ lệ f của từng vector và dùng tính thuần nhất bậc một suy ra $f(u+v)\ge f(u)+f(v)$. Suy ra f lõm trên miền không âm. Min hai hàm lõm có miền dưới đồ thị là giao của hai tập lồi. B nửa xác định dương. Không áp dụng kết quả cho tọa độ âm.

## 3. Bộ giải và API

Dọc tia u cố định, giải $as-bs^2+\min(ds,es^p)$ trên [0,1]. Điểm gãy là $(e/d)^{1/(1-p)}$. Tối ưu đoạn đầu bằng parabol, đoạn sau bằng chia đôi đạo hàm giảm. Tại điểm gãy lấy tổ hợp lồi của hai siêu gradient đang hoạt động. Với một siêu gradient g,

$$UB=L(x)+\max(0,\max_k g_k)-g^\top x.$$

Giữ UB thấp nhất và nghiệm khả thi tốt nhất, kể cả nghiệm Grid. Ở x=0 dùng mặt phẳng đỡ của nhánh thuần nhất tại u dương. Chênh UB với nghiệm tốt nhất chỉ áp dụng cho L. Mở rộng sau tối ưu đến s lớn nhất còn L≥0 có thể tăng U và làm giảm L. Phải đánh giá lại L sau mở rộng. Không dùng gap trước mở rộng để tuyên bố tối ưu bước sau.

~~~text
Đọc code/api.py, code/run.py, code/solve.py, code/retry.py
audit(F,C,query,rng,model,kind,arm,boundary)
    gate V11 từ F và mean(C), đóng thì giữ nguyên
    arm=full dùng K kênh, mean dùng 1 kênh trung bình
    anchor dùng mean và K ứng viên, prior 1/2 và 1/(2K)
    với anchor, w = max(w_mean, 0.5*w_bank_plus_mean) theo từng ca
    giảm stake từng kênh gốc để giữ dương cho mọi lớp
    mua đúng 24 nhãn khác nhau sau khi mở gate
    giải L, giữ nguyên nếu L <= 1e-9
    nếu boundary thì tăng s dọc tia và kiểm L lại
    trả các chỉ số đã mua, trọng số gốc, tỷ lệ giữ, surplus và gap
~~~

Chạy bash replay.sh quick trong bản giải nén mới để rà toán học và API. Chỉ dùng bash replay.sh all khi cần tái lập từ dự đoán. Chế độ refit cần mạng cho các nguồn mới. Không chạy Python với -O. Bảng results và validation trong ZIP tách biệt. Chọn side=top, K=3, R=32 cho bảng chính. Khi so K, chỉ dùng R=8 ở hai split đầu. Không cộng lặp các lượt K=3.

## 4. Phát hiện nào đủ mạnh để tiếp tục?

| Điểm so | 32 bộ phát triển | 6 bộ bổ sung |
|---|---:|---:|
| Full − Grid, K=3, cùng nhãn | +0,001061 | +0,000143 |
| Full − SingleMean, K=3 | −0,001721 | −0,001613 |
| Anchor tới biên − Mean tới biên, K=3 | +0,002999 | +0,000299 |
| Cùng so sánh đến biên, K=100 | +0,001585 | −0,001096 |

Full thắng Grid 38/38 bộ ở phép so chính. Đối chứng khó nhất là trung bình được kiểm định riêng với cùng quyền tăng tới biên. Anchor tới biên thắng 12/32 và 4/6 ở K=3, chỉ 2/6 bộ mới có U dương. Bỏ OSULeaf, chênh trên 5 bộ đổi thành −0,000131. Tất cả 38 bộ hiện đã được xem. Không tái gọi sáu bộ này là xác nhận độc lập cho V14.

## 5. Bản đồ sang V14

1. [Phân bổ bằng chứng](../../V14/01_Diversity_Aware_Evidence_Allocation/README.md) nếu nghi nhiều kênh giống nhau đang nhận thừa prior. Cố định w và stake để đo đúng nguyên nhân.
2. [Độ phức tạp hiệu dụng](../../V14/02_Effective_Model_Complexity/README.md) nếu muốn chứng minh có thể thay K bằng số hướng đại diện kèm sai số xấp xỉ. Ưu tiên lý thuyết.
3. [Bảo vệ trung bình](../../V14/03_Adaptive_Mean_Protection/README.md) nếu muốn hạn chế mất U ở lô ít bất đồng và K lớn. Chọn luật trước khi hỏi để không phải chia rủi ro sau khi xem nhãn.

**Lệnh giao việc cho chat mới** — Kiểm một hàng của summary.csv và một trường hợp API. Ghi rõ có dùng anchor và boundary hay không. Sau đó chỉ triển khai một nhánh V14 được chỉ định. Nếu chưa chọn, bắt đầu V14.2 bằng phản ví dụ và định lý nén.
