# V14.1 · Diversity-Aware Evidence Allocation

**Trạng thái** · Thiết kế mới, chưa chạy trên benchmark. Nhánh này giữ nguyên K mô hình trong không gian lựa chọn. Chỉ thay cách chia prior của vốn. Đọc [bài toán](../../PROTOCOL.md) và [công thức V13.3](../../V13/03_Multi_Model_Generalization/README.md).

## 1. Động cơ và giả thuyết có thể bác bỏ

Giả sử có 9 bản gần giống A và một B khác hẳn. Chia đều mười kênh dành 90% prior cho nhóm A. Nếu tám bản chỉ là bản sao, sự thay đổi prior đến từ cách lập danh sách. Mục tiêu P0 là để nhân bản một dự đoán không làm thay đổi tối ưu chứng nhận. Mục tiêu P1 là cải thiện U khi mô hình gần trùng. P0 có chứng minh đại số. P1 phải kiểm nghiệm, vì dự đoán khác biệt có thể rất tệ.

Với một đỉnh k, $S(e_k)^{1/p}=(\pi_k e^{a_k})^{1/t}z_k$. Do đó prior đi vào log bằng chứng qua $\log \pi_k$. Ở t=24, đổi prior của B từ 0,1 lên 0,5 nhân phần dương nhánh α với $5^{1/24}\approx1,0694$. Không suy ra U tăng 6,94% vì còn số hạng tuyến tính, Gram, nhánh β, gate và xác suất chuyển.

## 2. P0 — Nhân bản chính xác

Xét nhóm g có các dự đoán trùng trên mọi hàng và lớp. Yêu cầu cùng w, stake, offset, dãy nhãn, a và z. Tổng trọng số hành động là $m_g$, tổng prior $\Pi_g$. Theo Hölder,

$$\sum_{k\in g}\pi_k^{1-p}x_k^p\le\Pi_g^{1-p}m_g^p.$$

Đẳng thức tại $x_k=m_g\pi_k/\Pi_g$. Các hạng Q, z và B chỉ phụ thuộc tổng m vì dự đoán trùng. Gộp nhóm rồi phân lại theo tỷ lệ prior bảo toàn tối ưu L. Nếu solver có nhiều nghiệm cùng giá trị, so giá trị và dự đoán ở cặp nghiệm được ánh xạ, không yêu cầu mảng trọng số từ hai lần giải giống bit.

**Bẫy quan trọng.** Nhân bản A cũng có thể đổi trung bình của bank và qua đó đổi gate, w, stake hoặc lô top. Định lý trên chỉ nói về bài toán có các đại lượng đó được giữ cố định. Để kiểm bất biến toàn pipeline, dùng trung bình trên tập dự đoán duy nhất cho cả hai phía hoặc giữ trung bình gốc trước khi nhân bản. Tách thí nghiệm này khỏi baseline lịch sử. Không gộp gần trùng thành trùng chính xác.

Điều kiện chấp nhận P0 là sai khác L/n dưới 1e−9 ở điểm ánh xạ và dưới tổng hai gap/n cộng 1e−8 khi so hai bộ giải. Kiểm các mức nhân 2, 5, 20 và 100. Dùng ma trận xác suất gốc, không dùng nhãn dự đoán argmax. Nếu dùng hash để nhóm, xác nhận lại giá trị mảng.

## 3. P1 — Cụm gần trùng và prior theo mật độ

Định nghĩa khoảng cách công khai trên cả lô trước nhãn

$$d_{kl}=\sqrt{\tfrac1{2n}\sum_i\|C_{ik}-C_{il}\|_2^2}\in[0,1].$$

Tính trên các dự đoán duy nhất, không tái ước lượng sau khi mua nhãn. Thử hai quy tắc độc lập.

**A. Cụm có đường kính giới hạn.** Khởi đầu mỗi dự đoán là một cụm. Gộp cặp có khoảng cách complete-linkage nhỏ nhất nếu khoảng cách lớn nhất giữa các thành viên không vượt τ. Nếu hòa, dùng hash dự đoán đã chuẩn hóa, không dùng thứ tự nhập. Mỗi cụm nhận 1/J, chia đều cho các điểm duy nhất trong cụm. Ngưỡng thử trên hiệu chuẩn là 0, 0,02, 0,05 và 0,10. Số J thay đổi theo lô. Báo cả đường kính lớn nhất và cỡ từng cụm.

**B. Nghịch đảo mật độ.** Với bandwidth h>0, tại mỗi điểm duy nhất k,

$$r_k=\sum_l\exp[-d_{kl}^2/(2h^2)],\qquad
 \tilde\pi_k=\frac{r_k^{-\gamma}}{\sum_j r_j^{-\gamma}}.$$

Giữ số hạng tự thân để r≥1. Thử γ trong {0, 0.5, 1}. Dùng h là trung vị khoảng cách dương tới láng giềng gần nhất, sàn 1e−8, với duy nhất một điểm trả prior 1. Trộn sàn prior $\pi_k=(1-\lambda)\tilde\pi_k+\lambda/K_{\rm unique}$, λ=0,1. Chia phần mỗi điểm cho các bản trùng sau cùng. Sàn hạn chế việc bỏ rơi kênh hiếm. Đây là heuristic, không có định lý rằng kênh xa sẽ dự báo tốt.

Nếu dùng anchor V13, luôn dành 1/2 riêng cho M đã khóa và nhân prior ứng viên với 1/2. Nếu M bằng một ứng viên, vẫn lưu riêng vai trò để đối chiếu, chỉ gộp bằng đại số khi stake trùng. Không đổi luật lấy mẫu, gate, w, et, solver, ngân sách hay boundary trong P1.

### Mệnh đề C · Bằng chứng vẫn hợp lệ

Điều kiện hóa trên toàn bộ dự đoán công khai và các tham số học từ nguồn độc lập. Khi đó prior mới là hằng số, tổng bằng một. Tổng có trọng số của các martingale khởi đầu 1 vẫn là martingale. Áp dụng nguyên chứng minh V13.3. Nếu chọn prior tối đa hóa L sau nhãn, lập luận này không còn đủ. Một phương án hợp lệ là trộn các prior bằng trọng số chốt từ trước. Với chung vốn thành phần, đó chỉ là một prior trung bình. Không cấp trọn α cho từng prior rồi tự chọn.

## 4. Chi tiết triển khai

~~~text
public_bank -> deduplicate_exact -> pairwise_distances
fit_prior(unique, mode, params) -> vector dương có tổng 1
scatter_prior(unique_prior, original_to_unique) -> prior gốc
freeze gate, clocks, w, eta, original_mean and queried indices
for prior in fixed_list:
    recompute b from the same a, z and prior
    run solve and evaluate at maximum margin
    evaluate boundary separately on the chosen ray
    record gain, U, bad, harm, gap, entropy, cluster sizes
~~~

- code/v14_1/geometry.py tính D² qua Gram của dự đoán trải phẳng. Chặn sai số âm số học sát 0, đối chiếu cách trừ trực tiếp. Tránh lưu tensor n×K×K×C. 
- priors.py nhận duy nhất dự đoán, mapping và cấu hình. Trong code/run.py hàm observed trả luôn state đã dùng prior đều, vì vậy cần tách a,z,Q,B trước khi tạo state. Với anchor có thể dùng api.prefix(pub,I,Y,prior). Không chỉ sửa x khởi tạo vì như vậy prior thực không đổi.
- replay.py kiểm checksum các chỉ số, nhãn và stake giống nhau giữa mọi prior trong một ô. Giữ ngân sách 24, n=128, α, β và giá như V13.
- audit_prior.py hoán vị ứng viên, nhân bản và chèn một mô hình nhiễu rất khác số còn lại. Kiểm trường hợp mọi ứng viên trùng F không được sinh gain giả.

## 5. Lộ trình và kết luận được phép

| Bước | Đối chứng và phép thử | Quyết định |
|---|---|---|
| S0 | Bản sao, đổi thứ tự đầu vào, một điểm duy nhất, nhiều khoảng cách bằng nhau | Tổng prior lệch dưới 1e−12, mọi phần tử dương, không đọc nhãn, định lý nhân bản đạt |
| S1 | γ=0 trên bank duy nhất và không có bản sao | Trở về prior đều V13 với cùng chỉ số. U từng ô lệch dưới 1e−8 |
| S2 | 1 nhóm tốt đông, 1 kênh nhiễu xa và tình huống đảo lại | Phải báo trường hợp prior đa dạng gây hại. Nếu luôn thắng, rà nhãn rò rỉ hoặc mô phỏng quá dễ |
| P1 | K=100 top, cùng thiết kế anchor và boundary, so với prior đều, prior chỉ loại bản trùng, chia cụm, inverse density | Chọn quy tắc trên hiệu chuẩn. Báo hiệu U và L/n, độ ổn định theo họ |
| P2 | K=3,5,10,20,50,100, top và random, peer và up | So thêm MeanMax kiểm định riêng. Muốn nói hơn trung bình cần thắng chính đối chứng này |

Nếu tăng L mà U không tăng, kiểm tra L có đổi tỷ lệ chuyển và bước thực hay chỉ bảo thủ hơn. Nếu chỉ tốt ở kho có bản sao nhân tạo, thu hẹp phát biểu thành tính bất biến. Nếu mô hình xấu hiếm nhận quá nhiều prior, thử trộn prior theo chất lượng dự báo ngoài bộ với prior hình học, ghi riêng như P3.

**Lệnh giao việc cho chat mới** — Chạy P0 và đối chiếu S1 trước khi mở P1. Không đổi mẫu hay thêm gate. Tách rõ giá trị của chống trùng chính xác và của đa dạng gần đúng.
