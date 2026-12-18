# Research Execution Specification · ECG V12 · Optimal Switching Policy

## 1. Hợp đồng

Thư mục gốc là V12_Optimal_Switching_Policy. Không chỉnh hướng Adaptive Sampling hoặc thêm ứng viên thứ hai. Đầu vào F,C là ma trận xác suất 128 × K, hàng chung thứ tự, cột chung thứ tự lớp. Nhãn nguyên bắt đầu từ 0. Hai mô hình đóng băng. Có họ ET, RF, LR và chế độ up, peer. Chỉ quy trình tạo dữ liệu và chấm điểm được đọc nhãn chưa mua. Khi chạy trực tuyến, chỉ callback query(i) trả nhãn của i đã chọn. Không dùng RNG biết trước nhãn, nhánh lấy mẫu tự thay đổi theo nhãn, hoặc cấp vector nhãn vào API quyết định.

Một lô đã hỏi t nhãn chỉ được áp dụng cùng một s trên 128−t hàng còn lại. Giá c, cap T thuộc {(0.03,64),(0.03,24),(0.003,64)}. Quyết định bỏ qua trả t=s=p=0. Tại mốc cuối bắt buộc dừng. Nếu từ chối sau khi hỏi nhãn, vẫn ghi nhận chi phí. Mỗi lần kiểm định có đúng một lần rút đồng xu cuối cùng hoặc tích phân chính xác theo p. Hành động thực tế là s hoặc 0.

## 2. Các kết quả toán bắt buộc

Chứng minh chi tiết nằm ở paper/paper.tex, trang 1–4 trong PDF. Các điều kiện dưới đây ràng buộc triển khai.

**T0. Hình học**. Đặt dᵢ(y) = (‖Fᵢ‖²−‖Cᵢ‖²)/2 + Cᵢy − Fᵢy, qᵢ = ‖Cᵢ−Fᵢ‖²/2 và bᵢ = max(10⁻¹², −min_y dᵢ(y)). Tổng trên phần còn lại là D, Q. Khai triển bình phương cho G(s)=s[D+(1−s)Q]/128. Trung bình d theo F là −q, do đó b≥q. Đừng thay G bằng sD/n.

**T1. Vốn tại giá trị thật**. Lấy w>0 cố định với w≥b−ρq, ρ bằng 0 hoặc 1. Ở lần j, xác suất lấy i còn lại là wᵢ/Hⱼ với Hⱼ là tổng trọng số trước lượt, η thuộc (0,1). Gọi Sⱼₜ là tổng d từ lượt j qua t, Aⱼₜ=Hⱼ/η+Sⱼₜ+ρQⱼ₋₁. Tính

$$W_t(r)=\prod_{j=1}^t\frac{1+\eta(d_{I_j}+\rho q_{I_j})/w_{I_j}}{1+\eta(S_{jt}+\rho Q_{j-1}+r)/H_j}.$$

Thế r=Dₜ, mẫu số là kỳ vọng có điều kiện của tử số từng lượt, mỗi thừa số cũ bất biến. Vốn là martingale dương khởi đầu 1. Lấy a=log Wₜ(0), L=Σ 1/Aⱼₜ. Tính lồi của −log cho log Wₜ(Dₜ) ≥ a−LDₜ. Chỉ dùng sau ít nhất một quan sát.

**T2. Hai ngưỡng đồng thời**. α=0,01, β=0,00005, ε=10⁻¹⁰. Đặt κ(0)=0. Với s>0,

$$\kappa(s)=\exp[-a-L(1-s)Q+\epsilon]\max\{1/\alpha,\ s/(e\,128\,\beta L)\}.$$

Tại lịch sử dừng, yêu cầu tích phân κ theo phân phối hành động ≤1. Khi z=−D−(1−s)Q≥0, dùng z exp(−Lz)≤1/(eL), tích phân trước theo hành động rồi dùng dừng bị chặn. Suy ra P(s>0 và G≤0)≤α, E[(-G)₊]≤β trên ngẫu nhiên lấy mẫu và đồng xu. Không bao gồm chi phí, không có điều kiện đã chuyển, không khẳng định bảo đảm trên nhóm con.

**T3. Tối ưu hành động cuối**. M là dự báo tổng D còn lại, không phải trung bình mỗi phần tử. Trên s>0, κ lồi, f=s[M+(1−s)Q]/128 lõm. Jensen có điều kiện trên phần dương thay cả phân phối bằng trung bình có điều kiện mà không tăng chi phí và không giảm thưởng. Giữ khối lượng ở 0 riêng. Khi f>0, p=min(1,1/κ). Tách miền theo κ=1 và điểm đổi nhánh của max. Nghiệm nhỏ của đạo hàm phần exp(−LQs) s(M+Q−Qs) cho u bên dưới. Miền bị giới hạn bởi β sau điểm đổi nhánh giảm trên phần thưởng dương. Đây là tối ưu trong lớp chứng nhận đã định.

~~~text
Nếu M+Q <= 0 thì trả (0,0)
Nếu Q=0 và dự báo nhất quán M=0 thì giữ
s0 = cận dưới sau 44 lần chia đôi tìm s lớn nhất có logκ(s)<=0
Nếu logκ(1)<=0 thì s0=1
A = M+Q
r = L*Q
u = 2*A / (2*Q + r*A + hypot(2*Q,r*A))
K = e*128*β*L/α
s = min(1,A/(2*Q),max(s0,min(u,K)))
p = exp(-max(0,logκ(s))) nếu s>0, còn lại 0
Trả s,p,p*f(s)
~~~

Với Q=0, M>0 giả định, dùng giới hạn u và A/(2Q) tiến tới vô cùng. Tính log trên số thực độ chính xác kép. Dùng cùng một hệ số δ cho α và β tương đương gọi solve với a+log δ. Không áp dụng δ hai lần.

**T4. Bellman**. Nếu biết luật nhãn có điều kiện, Bⱼ là giá trị dừng tối ưu ở mốc tⱼ. V cuối = B cuối. Ở mỗi mốc trước đó, Vⱼ=max(Bⱼ,E[Vⱼ₊₁|lịch sử]−cΔt/128). Tại gốc so sánh 0 với E[V₁|thông tin công khai]−ct₁/128. Chứng minh bằng quy nạp ngược, điều kiện theo hành động đầu. Chỉ đúng cho luật lấy mẫu, mốc và lớp chứng nhận đã cố định.

**T5. Phân rã sai số**. Hai hành động có hệ số góc theo M trong [0,1/128]. Hiệu giá trị tại M thật giữa hành động tối ưu và hành động cho M dự báo không vượt |M−M dự báo|/128. So sánh dấu của lợi thế tiếp tục dự báo với lợi thế thật khi dùng chính sách đã học về sau. Chọn sai dấu mất tối đa sai số tuyệt đối của lợi thế. Cộng kỳ vọng trên toàn quỹ đạo tiềm năng theo quy nạp cho định lý 3 trong bản thảo. Đây không phải ước lượng sai số ngoài mẫu.

## 3. Luồng học và đánh giá

~~~text
Với mỗi mức giá
    Huấn luyện bộ định tuyến V11 bằng sáu bộ lịch sử
    Để riêng từng bộ khi tạo tuyến lịch sử cho chính bộ đó
    Lưu ứng viên điểm cao nhất và điều kiện điểm > 0 riêng
    Sinh thứ tự bằng đồng hồ mũ chia cho w, giấu phần chưa đến
    Tại t trong [4,8,12,16,24,32,48,64]
        X = đặc trưng công khai và tiền tố
        B = max(10^-12, tổng b chưa xem)
        Chỉ trên tập học, khớp M/B với mục tiêu D/B
    Với mỗi trần và kiểu hành động, duyệt ngược từ mốc cuối
        s,p = hành động cho M dự báo
        g = p*s*(D+(1-s)*Q)/128 trên dữ liệu lịch sử
        Ở mốc cuối đặt value = g
        Ở các mốc khác
            future = value - c*Δt/128
            Học hồi quy (future-g)*128/B từ X,s,p,p*f(s)*128/B
            value = future nếu dự báo dương, ngược lại g
    Học quyết định bắt đầu từ trung bình value trên lô trừ c*4/128
Trên lô mới
    Bỏ qua nếu điểm bắt đầu <=0
    Từng mốc, chỉ lấy thêm nhãn đủ đến mốc
    Dừng nếu ở trần hoặc lợi thế dự báo <=0
    Tính s,p. Rút đúng một đồng xu cho lô
    Chấm phần còn lại. Trừ chi phí tất cả nhãn đã mua
~~~

ExtraTrees hồi quy 40 cây, độ sâu 14, max_features 0,85. Lá tối thiểu 128 cho M, 160 cho lợi thế. Quyết định bắt đầu dùng 160 cây và lá tối thiểu 12. Các seed nằm trong learn.py. Mô hình sau dùng dự đoán trong mẫu khi xây dựng mục tiêu lịch sử. Cần đánh giá tách chéo trong nghiên cứu tiếp. Không điều chỉnh mô hình bằng nhãn đánh giá.

## 4. Module và đầu ra

| Đường dẫn | Trách nhiệm |
|---|---|
| code/pools.py, peer_fit.py, generate.py | Kiểm tra nguồn, chia theo nhóm, huấn luyện, lưu pools/*.npz |
| code/auditor.py, sim.py, decision.py, router.py, apply.py | Mã nền lịch sử, hình học, vốn và định tuyến V11. Hằng số ngoài decision.py của bộ cũ chỉ dùng trong đối chứng lịch sử |
| code/design.py | Sinh locked_routes.csv và kiểm tra 1.560 tuyến đã có |
| code/state.py | Tạo X quan sát được, H đại lượng vốn, D riêng cho học và chấm |
| code/options.py | Bộ giải joint, det, full |
| code/learn.py, score.py | Học Bellman xấp xỉ, phát lại theo lô và tách các thành phần |
| code/online.py | API run dùng callback và một lần rút cuối |
| code/check.py | Kiểm tra lưới, bài toán liệt kê hết, callback |
| code/stats_report.py | Đối chiếu V11, bảng trung bình, khoảng ghép cặp, kiểm định dấu |
| code/sensitivity.py | Thăm dò giảm ngưỡng, kiểm tra rủi ro, mức trần biết trước |
| code/rivals.py | 3 dự báo × 5 xác suất tối thiểu × 4 quy tắc dừng dự phòng, chọn trên tập học |
| code/finalize.py | Chênh lệch bổ sung, hình, quyết định sàng lọc |
| results/ | Bảng theo lô nén, theo bộ, theo họ, theo giá và trần |
| reference/ | Năm bảng để kiểm tra chạy lại |

## 5. Ma trận kiểm thử

| ID | Cách kiểm | Điều kiện PASS |
|---|---|---|
| S01 | sha256sum và generate.py | Mã nguồn, tệp dữ liệu và tuyến khớp băm. Không dùng python -O |
| S02 | generate.py | Không trùng nhóm huấn luyện với đánh giá. Peer tách nhóm, cùng số nhóm. Nhãn lô khớp nguồn |
| S03 | sim.read và score | d đúng từng hàng tới 2×10⁻¹⁴. X không đọc nhãn tương lai |
| S04 | design.py | Đủ 1.560 tuyến cũ đúng ở cả hai giá |
| S05 | check.numerical | 10.000 trạng thái × 4.097 điểm và 10.000 phân phối thử không hơn nghiệm quá 10⁻¹³, kiểm tra đầu vào sai |
| S06 | check.tree | 4.096 đường, E vốn dừng sai lệch ≤10⁻¹², không vượt α và β, Bellman khớp tích phân trực tiếp và hơn mốc cố định tốt nhất trên ví dụ |
| S07 | check.replay | 120 callback, không lặp nhãn, 15 bỏ qua ở cấu hình này, điểm Brier trực tiếp và quyết định khớp tới 2×10⁻¹² |
| S08 | score.py | log p + log κ ≤10⁻⁸ với p>0 trên các nhánh chính |
| S09 | stats_report.py | 2.400 bản ghi V11 lịch sử, 7 chỉ số, sai số tuyệt đối ≤10⁻¹² |
| S10 | sensitivity.py | 798.720 đường chính thỏa chặn theo vốn, U không vượt trần biết trước, δ=1 khôi phục phương pháp gốc |
| S11 | replay.sh all | Năm bảng khớp với atol và rtol bằng 10⁻¹⁰ |

Nếu kiểm tra kỹ thuật sai, tạm dừng kết luận số, truy nguyên hàng sai đầu tiên, đối chiếu vector và bản gọi lần lượt, kiểm tra ánh xạ cột lớp, quy ước tổng D, mẫu số 128, chi phí, chỉ số mốc và seed. Chỉ phân tích lại sau khi ghi thay đổi và tái chạy. Không coi lỗi mã là thất bại của ý tưởng.

**Sàng lọc nghiên cứu.** Dùng đúng DESIGN.md. Cận dưới bootstrap theo bộ cho Joint trừ V11 và Joint trừ SameStop đều dương trên sáu bộ mới. Bad không tăng quá 0,0005 và Harm không tăng quá 0,00002 so với V11. Đã đạt. So sánh nghiêm ngặt yêu cầu cả hai rủi ro thực nghiệm không tăng, chưa đạt. Các kết quả yếu hoặc trái chiều được giữ và phân loại thăm dò. Không dùng bảng hậu nghiệm thay kết quả đã khóa. Không kết luận rủi ro giảm nếu khoảng của hiệu còn chứa 0. Không suy ra tỷ lệ chấp nhận hội nghị từ tiêu chí trên.
