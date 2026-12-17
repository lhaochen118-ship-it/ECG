# V13.1 · Adaptive Sampling — Khi nào đổi mẫu có ích hơn tung đồng xu?

**Trạng thái** · Bằng chứng gần nhất là V12 Adaptive Sampling. Đây là đề cương V13, chưa có kết quả V13 cho hướng 1. Đọc [hợp đồng](../../PROTOCOL.md) và mở ECG_V12_Adaptive_Sampling.zip. Trong đó đọc REPORT_V12_Adaptive_Sampling_VI.md, SPEC_V12_Adaptive_Sampling.md, paper/paper.tex và code/terminal, margins.cpp, transfer, online. Xác nhận tên file bằng cây thư mục khi giải nén.

## 1. Điều cần giải thích

Ở sáu bộ bổ sung V12 với trần 64, U của V11 là 0,012375. Học trọng số tĩnh cho 0,012404, đổi theo thời điểm không nhìn nhãn 0,012416 và phản hồi nhãn 0,012415. Chênh cuối với V11 có CI [−0,000018, 0,000085]. Thay mạnh mọi mốc từng cho −0,003851 và đã kiểm lại NumPy. Trong phân tích cuối kỳ, DeadCap và CoinMatch cùng đạt 0,011978, PreserveRelease đạt 0,011983, UniformCoin đạt 0,012421. Không trộn số ở hai giao thức. Xem báo cáo gốc để khớp trần.

Nếu một chính sách lấy mẫu khác chỉ thay đổi xác suất được phép chuyển, có thể giữ luật cũ rồi tung đồng xu và đạt cùng kết quả. Phải tách ba cơ chế có thể cùng làm tăng U.

- Chỉ số i được hỏi quyết định ca nào bị loại khỏi tập hưởng lợi.
- Nhãn của i thay đổi bằng chứng, ảnh hưởng tỷ lệ pha và các lần hỏi sau.
- Việc thay xác suất tự tạo hiệu chỉnh xác suất. Đây có thể là nguyên nhân thực sự của phần tăng.

## 2. Từ xác suất đến giới hạn thông tin

Cố định tiền tố. Gọi $\pi_i=w_i/H$ là luật tham chiếu, $p_i>0$ là luật mới dựa trên thông tin hiện có. Nếu $Z_i$ là thừa số vốn đúng ở lượt đó theo luật cũ thì

$$\mathbb E_p[(\pi_I/p_I)Z_I\mid\mathcal F]=\sum_i\pi_i Z_i=1.$$

Cộng $\log\pi_I-\log p_I$ vào log vốn. Giữ nguyên mẫu số theo luật tham chiếu, không hiệu chỉnh hai lần. Trung bình phần hiệu chỉnh log bằng $-D_{\rm KL}(p\|\pi)$, luôn không dương. Vì vậy đổi phân phối nhiều lần có thể bào mòn bằng chứng dù tìm ra ca giàu thông tin. Đây là kết quả đúng theo điều kiện, chưa chứng minh tác động ròng đến U.

Với lần cuối, xét ngưỡng V12 $h=\max(\log(1/\alpha),-1-\log(n\beta L))+10^{-10}$. Tính lại a, L, Q sau khi giả sử i có lớp y, bao gồm các hiệu chỉnh cũ, chưa gồm hiệu chỉnh lượt này. Cho tỷ lệ tối thiểu $s_{\min}$ đã khóa,

$$m_i(y)=a_i(y)+(1-s_{\min})L_i(y)Q_i-h_i(y).$$

Khi điều kiện phát hành chỉ là đủ mức pha, chuyển được nếu $p_i\le \pi_i\exp(m_i(y))$. Nếu có fallback, cần kiểm riêng từng nhánh, không áp ngưỡng này cho mọi hành động. Với Q=0 dùng quy tắc gốc trực tiếp. Hãy tính trong miền log.

### Mệnh đề A · Khả năng mô phỏng

Với nhãn cố định và chỉ báo chuyển $B_i$, khối lượng cần giữ cho chỉ số i là $p_i B_i$. Luật cũ có thể mô phỏng đúng phân phối chung của chỉ số được hỏi cuối và hành động dương khi và chỉ khi $p_iB_i\le\pi_i$ cho từng i. Điều kiện cần do tổng khối lượng tại i tối đa là $\pi_i$. Điều kiện đủ bằng cách sau khi hỏi i, chuyển với xác suất $p_iB_i/\pi_i$ và dùng đúng tỷ lệ s của chính sách mới. Trước khi biết nhãn phải bảo đảm điều kiện cho mọi lớp khả dĩ nếu muốn mô phỏng phổ quát.

Ví dụ $\pi=(0.5,0.5)$ và $p=(0.7,0.3)$. Nếu chỉ i=2 được chuyển thì đồng xu sau khi hỏi i=2 có xác suất 0,6. Nếu i=1 cũng được chuyển, khối lượng 0,7 tại i=1 vượt 0,5. Không thể mô phỏng đúng chỉ số. Điều này chưa chứng minh U tăng.

### Mệnh đề B · Đo phần không thể tái tạo

Đặt $r_i=p_iB_i$ và $E=\sum_i(r_i-\pi_i)_+$. Luật cũ tối đa hóa khối lượng dương khớp đúng chỉ số và đúng s bằng $\sum_i\min(r_i,\pi_i)$, đạt bởi đồng xu cắt ngọn. Khi chỉ khác lần cuối, cùng tiền tố, cùng số lượt trả phí, các nhánh không phát hành giữ F, hiệu U của chính sách mới so với đồng xu cắt ngọn là

$$\Delta U_{\rm residual}=\sum_i(r_i-\pi_i)_+G_i(s_i),\quad |\Delta U_{\rm residual}|\le E(n-t)/n.$$

Lý do là phần chung triệt tiêu và mỗi ca có nửa Brier trong [0,1]. Việc cắt ngọn chỉ loại hành động dương, không thể tăng Bad hoặc Harm khi so với luật đích dưới phân phối tương ứng. Agent phải chứng minh lại khi có fallback hay phí thay đổi. Hãy báo E, phần dư có dấu và đối chứng UniformCoin riêng.

## 3. Thuật toán V13 dự kiến

Ưu tiên kiểm tra P0 trên lượt cuối ở trần 24. Sau đó thêm 16 và 64. Không điều chỉnh bộ định tuyến hay quy tắc dừng để cứu kết quả. P1 chỉ thay hai lượt cuối sau khi P0 đã tái lập.

~~~text
Với mỗi tiền tố đạt lần cuối
    Tính pi và mọi m[i,y] từ vector dự đoán, không đọc y thật
    Tính cap[i,y] trong miền log
    Dùng xác suất lớp dự báo từ 6 bộ hiệu chuẩn để xếp hạng chuyển khối lượng
    Sinh p cho từng ứng viên, có p >= 0.05*pi, tổng 1
    Giới hạn KL(p||pi) theo lưới đã chốt trên calibration
    Khóa p trước khi mua nhãn. Cập nhật vốn bằng pi/p
    Trong bộ chấm riêng, cộng chính xác theo từng i ở bước cuối
    Ghi U, Bad, Harm, E, residual và tỷ lệ chuyển
~~~

Gợi ý tạo p bằng cách chuyển một lượng δ giữa một cặp nguồn–đích. Liệt kê δ tại 0, biên sàn, biên KL và các điểm chạm cap của cả hai ca. Thử ngay hai phía điểm gãy bằng nextafter. Đây là tìm kiếm hữu hạn thăm dò, không phải chứng minh tối ưu U. Giá trị dùng để xếp hạng phải dự báo cả phần lợi ích còn lại, không dùng D thật. Ở P1 chỉ liệt kê hai tầng cho lô nhỏ rồi đối chiếu Monte Carlo.

## 4. Mô-đun, phép thử và quyết định

| Mô-đun mới | Việc làm | Tiêu chí |
|---|---|---|
| correction.py | Tích hiệu chỉnh và KL | Liệt kê lô 4–7 ca bằng phân số, kỳ vọng vốn sai dưới 1e−12. Bỏ hiệu chỉnh phải có phản ví dụ |
| caps.py | Từng lớp giả định | Kiểm cả biên bằng nhau và ±1e−9 so với code gốc. Không cấp nhãn ẩn cho hàm |
| coin_projection.py | Mô phỏng và cắt ngọn | Ví dụ hai ca đúng 0,6, E bằng 0 hoặc 0,2 theo kịch bản. Hiệu U khớp tổng dư trong 1e−10 |
| terminal_eval.py | Mốc cuối chính xác | Khi p=π khớp đối chứng gốc. Tổng xác suất sai dưới 1e−12, không trùng chỉ số |
| two_step.py | Hai lần cuối | Liệt kê đúng mọi cặp có thứ tự, so MC theo sai số chuẩn. Nếu lệch kiểm lại đồng hồ và tiền tố |
| report.py | So tách cơ chế | Có V11, FrozenLearned, NoFeedback, CoinMatch, UniformCoin, PreserveRelease, ứng viên mới và giữ nguyên |

Mục tiêu chính là hiệu U so với UniformCoin ở trần 24 với cùng mức rủi ro định trước. Báo thêm chênh Bad và Harm, không suy ra tương đương rủi ro từ hai điểm trung bình. Nếu E gần 0, ưu tiên viết định lý giới hạn khả năng cải thiện. Nếu E lớn mà phần dư âm, sửa dự báo giá trị của ca bị loại. Nếu thắng UniformCoin nhưng thua NoFeedback thì chưa có bằng chứng cho lợi ích phản hồi nhãn.

**Lệnh giao việc cho chat mới** — Mở ZIP hướng 1, tái lập một ô V12, viết test phân số và coin_projection trước. Chạy P0 với kết quả gốc giữ nguyên. Báo phần tăng nào do lấy mẫu, phần nào do đồng xu. Chưa ghép dừng tối ưu hoặc nhiều mô hình.
