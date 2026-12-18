# Ghi chú chứng minh · Mua nhãn khi mất cơ hội dự đoán

## 1. Hợp đồng cho một lượt cuối

Dùng ký hiệu PROTOCOL.md ở gốc kho. Cố định tiền tố t nhãn, tập còn lại R, n ban đầu, πᵢ=bᵢ/∑b, bᵢ=max(10⁻⁹,−min_y dᵢ(y)). Đặt cược η=0,9. Luật mua cuối có pᵢ=πᵢ xᵢ, 0,05≤xᵢ≤4, ∑πᵢxᵢ=1. Tất cả x được quyết định trước khi thấy nhãn tiếp. Nếu chọn i và thấy y, dùng bước pha s∈[0,1] trên R bỏ i với xác suất γ. Hành động còn lại là giữ F. Không chuyển khi s=0.

Viết W(r) là vốn tham chiếu của PROTOCOL.md với ρ=0, tính tại lá đã mua i và có tổng còn lại r. Đặt L=∑1/Aⱼ, a=log W(0), Q=∑q trên phần còn lại. Định nghĩa

$$h=\max\{-\log\alpha,-1-\log(n\beta L)\}+10^{-10},\qquad m=a+LQ-h,\qquad \lambda=LQ.$$

Điều kiện đủ cho phép chuyển là

$$x_i\gamma\exp(\lambda s)\le \exp(m).$$

Thật vậy, ở tổng thật D, vốn thực bằng W(D)/xᵢ. Mỗi mẫu số là kỳ vọng của tử trước khi hỏi dưới luật tham chiếu, đổi luật được bù bởi πᵢ/pᵢ. Kỳ vọng vốn tại điểm dừng hữu hạn bằng 1 từ đầu lô. Các mẫu số dương do η<1 và định nghĩa b. Từ log(1+D/Aⱼ)≤D/Aⱼ suy ra

$$\log(W(D)/x_i)\ge h+\log\gamma-L[D+(1-s)Q].$$

Nếu chuyển gây G≤0 với s>0 thì z=−D−(1−s)Q≥0. Khi đó γ≤α W(D)/xᵢ và γ(−G)≤(W(D)/xᵢ) exp(−h) s z exp(−Lz)/n≤β W(D)/xᵢ vì max z exp(−Lz)=1/(eL). Lấy kỳ vọng cho hai chặn. Dừng ngay tại tiền tố dùng x=1 và vốn tại tiền tố. Chọn giữa hai phương án theo thông tin tiền tố vẫn bảo toàn chứng minh. Không đòi hỏi dự báo đúng để có hai chặn. Hai chặn vô điều kiện theo ngẫu nhiên kiểm định, không phải chặn có điều kiện tại mọi tiền tố.

## 2. Tách bài toán thành các hàm lõm

Cho một luật dự báo có điều kiện cho các nhãn còn lại. Pᵢᵧ là xác suất y tại i. Sau khi thấy y, đặt

$$A_{iy}=Q_{-i}+\sum_{j\in R\setminus\{i\}} E[d_j\mid Y_i=y,\text{tiền tố}].$$

Đây là nơi trừ cơ hội của chính mẫu bị mua và cập nhật các mẫu khác. Với x cố định, lợi ích kỳ vọng tối đa tại lá, nhân n và bỏ thừa số πᵢPᵢᵧ, là

$$f(x)=\max_{0\le s\le1}\min\{x,\exp(m-\lambda s)\}\,g(s),\qquad g(s)=s(A-Qs).$$

Nếu A≤0 chọn s=0. Nếu A>0, đặt

$$u=\min(1,A/(2Q)),\quad v=\min\left(u,\frac{2A}{2Q+\lambda A+\sqrt{4Q^2+\lambda^2 A^2}}\right).$$

Khi Q=0 lấy u=1, khi λ=0 lấy v=u. Bước tối ưu là

$$s^*=\operatorname{clip}((m-\log x)/\lambda,v,u),\quad \gamma^*=\min(1,\exp(m-\lambda s^*)/x).$$

Nếu λ=0 dùng s*=u. Trên [0,u], g tăng, còn exp(−λs)g(s) đạt đỉnh ở v do giải g′=λg hoặc chạm biên. Sau u cả hai giảm khi g≥0, g<0 thua giữ F. So điểm giao của hai trần với [v,u] cho nghiệm trên.

**Tính lõm.** Khi x tăng, f lần lượt tuyến tính với độ dốc g(u), bằng xg((m−log x)/λ), rồi hằng. Ở miền giữa, f′=g−g′/λ≥0 và f″=(g″/λ²−g′/λ)/x≤0. Tại hai biên độ dốc chỉ có thể giảm, kể cả u=1 hoặc v=u. Với λ=0 kết quả theo min của hai hàm affine. Vì vậy

$$V_{\rm buy}=\frac{\max_{x}\sum_i\pi_i F_i(x_i)-c}{n},\qquad F_i(x)=\sum_yP_{iy} f_{iy}(x)$$

là bài toán cực đại hàm lõm với một ràng buộc ngân sách tuyến tính. Ký hiệu Fᵢ(x) ở đây là hàm giá trị, khác vector dự đoán gốc. So với V_stop=f_stop(1)/n để chọn có mua hay không. Phí đã mua t nhãn triệt tiêu trong phép so. Đây là tối ưu một bước với luật vốn và cận hành động cố định.

## 3. Sai số tính toán và regret

solve.cpp khởi tạo bằng các dây cung. Các đoạn cùng chỉ số có độ dốc không tăng. Sắp theo độ dốc rồi phân bổ đến khi hết ∑πx là tối ưu cho các dây cung bằng lập luận đổi chỗ. Chuyển thêm khối lượng từ cạnh có đạo hàm thấp sang cạnh có đạo hàm cao, tìm độ dài bằng chia đôi và chỉ dịch khi cải thiện. Giới hạn số vòng không làm mất chứng nhận sau đây.

Với nghiệm khả thi x và ε=10⁻⁸, lấy tiếp tuyến tại xᵢ+ε cho hướng tăng, xᵢ−ε cho hướng giảm. Vì tất cả độ dốc nằm trong [0,n], mỗi tiếp tuyến cao hơn Fᵢ(xᵢ) không quá nε tại xᵢ. Gọi d⁺,d⁻ là các độ dốc đó, d⁻≥d⁺. Với mọi z khả thi,

$$F_i(z_i)-F_i(x_i)\le n\varepsilon + d_i^+(z_i-x_i)_+ - d_i^-(x_i-z_i)_+.$$

Cộng với π rồi tối đa vế phải bằng cùng phép sắp hai đoạn mỗi chỉ số. Chia n cho cận δ ghi ở cột gap. Đây là cận theo mô hình và số thực, tính thực tế bằng float64, không dùng số học khoảng. Phiên bản grid và exchange_v1 dùng tiếp tuyến tại x. Độ phức tạp khởi tạo O(NJK+NJ log(NJ)) với N ca còn lại, J nút lưới và K lớp. Mỗi vòng đổi khối lượng quét O(N) và tối đa 35 bước tính đạo hàm O(K).

**Regret có điều kiện.** So với oracle biết luật nhãn có điều kiện thật trong cùng lớp hành động, cùng tiền tố và cùng chứng nhận. Dùng dấu mũ cho dự báo. Đặt

$$e_i=\sum_y\max_{s\in[0,1]} |P_{iy} g_{iy}(s)-\widehat P_{iy}\widehat g_{iy}(s)|,\qquad
 B=\frac1n\max\{ |E[D]-\widehat E[D]|,\max_x\sum_i\pi_i x_i e_i \}.$$

Cực đại trong eᵢ tính được từ hai đầu và đỉnh của đa thức bậc hai khi biết cả hai luật. Với mỗi hành động khả thi cố định, chênh giá trị giữa hai luật bị chặn bởi B vì γ≤1 và chi phí giống nhau. Tại dừng sớm, chỉ kỳ vọng D thay đổi. Chèn giá trị dự báo tại oracle và tại hành động đã chọn, bất đẳng thức tam giác cho

$$0\le V^*-V(\widehat a)\le 2B+\delta.$$

Nếu |A−Â|≤r đều, TV(Pᵢ,P̂ᵢ)≤τ đều, sai số kỳ vọng D khi dừng ≤r, thì B≤[r+2(n−t−1)τ]/n vì |g|≤n−t−1. Đây là cận phụ thuộc độ chính xác dự báo, chưa có tốc độ học r,τ từ dữ liệu. Không thay oracle bằng người nhìn trước toàn bộ nhãn. Đối chứng Ceiling thăm dò biết nhãn nên còn mạnh hơn oracle phân phối.

## 4. Khi nào thích nghi thắng mọi luật tĩnh trong lớp?

Cố định dãy chỉ số tiền tố và mọi dự đoán công khai. H là lịch sử nhãn ngẫu nhiên. X là đa diện tỷ lệ x chung. Với bắt buộc mua, cả hai phía được tối ưu s,γ sau khi thấy lịch sử và nhãn cuối. Đặt J_H(x)=∑πᵢFᵢ,H(xᵢ)/n. Khi đó

$$E\max_{x\in X} J_H(x)-\max_{x\in X}E J_H(x)\ge0.$$

Bất đẳng thức nghiêm đúng khi không có một x chung tối ưu hầu chắc chắn. Tính compact và liên tục cho nghiệm tĩnh x₀. Nếu chênh bằng 0 thì biến không âm max J_H−J_H(x₀) bằng 0 hầu chắc chắn, và chiều ngược lại trực tiếp. Trộn ngẫu nhiên độc lập với H không cải thiện tối ưu tĩnh. Một chứng cứ tính được là lấy giá trị khả thi thích nghi trừ cận trên tĩnh, trong đó nghiệm tĩnh dùng chung x bằng cách ghép mọi kịch bản vào trục lớp. Nếu hiệu dương thì không có nghiệm chung. Với sai số đồng đều B(H), chênh tối ưu giữa hai lớp thay đổi tối đa 2 E B(H).

witness.py cố định 14 nhãn theo argmax C, nhãn thứ 15 đều trên lớp, sau đó lấy luật hỗn hợp có điều kiện cho nhãn còn lại. Không đọc nhãn thật. Kết quả chứng minh sự tồn tại theo các luật dựng này, không chứng minh mọi bài toán thực tế đều có khoảng cách dương. Static trong thí nghiệm chính chỉ là một luật cụ thể.

## 5. Mở rộng hữu hạn

Trên cây hữu hạn, cho một luật tham chiếu dương với xác suất chọn dừng hoặc hỏi đã ấn định theo tiền tố. Ở lá ℓ đặt qℓ là tích xác suất hành động tham chiếu và xℓ là khối lượng hành động thực, cả hai loại xác suất nhãn. Mỗi sau-đáp-án chia lại đúng khối lượng hành động cha. Luật không nhìn trước là các đẳng thức dòng tuyến tính. Mỗi nghiệm dương sinh chính sách bằng cách chia khối lượng con cho cha. Hiệu chỉnh vốn ở lá bằng qℓ/xℓ. Tổng theo mọi đường dưới luật thực khôi phục kỳ vọng dưới luật tham chiếu cho mỗi lô nhãn cố định. Cần hiệu chỉnh cả xác suất dừng khi hai luật dừng khác nhau.

Nếu đặt cược trên mỗi tiền tố được cố định độc lập với biến tối ưu thì giá trị lá có dạng qℓ fℓ(xℓ/qℓ) nhân xác suất nhãn đường, trừ phí tuyến tính. Do đó toàn bộ bài toán vẫn lõm dưới ràng buộc dòng. tree.py kiểm tra hai lần hỏi, có thể dừng sau lần đầu. LP dùng dây cung. Trên đoạn j, lấy độ dốc dây cung bên trái và bên phải làm hai chặn trên kéo dài từ đầu tương ứng. Lấy chênh dốc nhỏ hơn nhân độ dài đoạn chặn phần vượt dây cung. Đoạn đầu dùng chặn bên phải, đoạn cuối dùng độ dốc âm phí làm chặn dưới dốc. Cộng sai số lớn nhất từng cạnh với trọng số tham chiếu. Các bài thử này dùng trần tổng hợp để kiểm solver, không tính là dữ liệu xác nhận. Kích thước cây vẫn có thể tăng theo hàm mũ.
