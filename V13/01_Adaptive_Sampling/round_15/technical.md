# Ghi chú kỹ thuật · Lượt 15

## Hai cách một lần hỏi có thể làm giảm U

Khi chọn chỉ số i, ta vừa trả c/128 vừa loại một cơ hội. Với bước pha s cố định và dự báo μ cho d, giá trị bị loại ước tính bằng s[μᵢ+(1−s)qᵢ]/128. Oracle biết D,Q sẽ chọn s gần clip((D+Q)/(2Q),0,1) khi Q>0. Thay D bằng dự báo chỉ cho một đặc trưng. Lịch sử dụng vốn và thời điểm dừng có thể quan trọng hơn chính số hạng mất cơ hội. Vì vậy các hệ số trong scores là siêu tham số, được so bằng U thực nghiệm. Không suy từ công thức này rằng Carry tối ưu.

Với H=∑w và πᵢ=wᵢ/H, Carry dùng f=c/(c+mean(q)) tính trước lần rút đầu. Điểm ở mỗi lần bằng 0,75 lần điểm SF cộng 0,25 lần dự báo log lịch sử trừ 0,5 f² clip(μᵢ/wᵢ,−1,1). Tính p từ 95% luật tỷ lệ w nhân exp(điểm) và 5% π. Luật nhánh u, cập nhật dự báo và chứng nhận vẫn như SF. Chỉ số có μ/w cao ít bị mua hơn khi f lớn, nếu các thành phần khác cố định.

## Thống kê dừng với trọng số nghịch xác suất

Với tập còn lại cố định, đặt rᵢ=dᵢ/wᵢ và b là một số chung biết trước lần hỏi. Với I theo p,

$$X=b+(r_I-b)\pi_I/p_I,\qquad E_p[X\mid\mathcal F]=\sum_i\pi_i r_i=D/H.$$

Điều này theo phép cộng trực tiếp và ∑π=∑p=1. Khi p=π, X=r_I từng đường. IPW dùng b=0, CV dùng b=∑μ/H. Cả hai dùng π/p≤20. Chặn này không hạn chế r ở mức 1 cho mọi thiết kế. Trung bình X qua thời gian là thống kê dừng trên các tập đang thay đổi, không phải ước lượng không chệch của D ban đầu tại lúc dừng. Chứng nhận dựa trên kỳ vọng của (u_I+d_I)/(p_I(∑u+D)) bằng 1 tại tổng thật, dừng bị chặn và kiểm tra vốn lượt 14. Thống kê X chỉ quyết định dừng không giải ngân. Bỏ qua lô từ đặc trưng công khai cũng không làm tăng hai chặn rủi ro.

## Tối ưu cặp với giá trị có dấu

Dùng cùng khối hai hàng hai cột và điều kiện không nhìn trước của lượt 14. Với tiền tố đã biết, cố định bước s bằng mức tối thiểu của router. Đặt rᵢ(y) là dự báo lớp, cᵢᵧⱼ𝓏 là giới hạn khối lượng từ vốn, qᵢⱼ là xác suất tham chiếu trong khối khác với qᵢ của mất mát. Xác suất chuyển đã tích phân là min(xᵢᵧⱼ,cᵢᵧⱼ𝓏). Chọn hệ số

$$h_{iyjz}=r_i(y)r_j(z)\frac{s}{128}\sum_{k\in R\setminus\{i,j\}}[\mu_k+(1-s)q_k].$$

Phí hai nhãn như nhau. Tối đa tổng h nhân min(x,c) cho mục tiêu dự báo tại s cố định. Khi bảo vệ khối lượng, thêm sàn của PairSafe. Cả hai bài toán vẫn khả thi vì x=q là nghiệm. Không giảm sàn vốn. Nếu biên dương ta có thể giữ s ở mức tối thiểu thay vì tiêu phần dư, biên tại s này đúng bằng biên dùng để tính c.

**Mệnh đề.** Trên khối 2×2, nghiệm tối ưu toàn cục cho mọi h hữu hạn đạt tại một trong các khối lượng hàng đầu sau đây. Lấy hai đầu miền khả thi, mọi tổng điểm gãy hai cạnh cùng hàng cùng nhãn đầu, và phần bù các tổng này cho hàng hai. Chỉ giữ điểm khả thi. Điểm gãy gồm cả hai biên cạnh.

**Chứng minh.** Chia miền mỗi x thành các khoảng tuyến tính bởi các c đã chặn vào miền. Cố định một khoảng cho mỗi biến. Khi khối lượng hàng là a, hai biến trong mỗi cặp phải có tổng a. Tính khả thi bắt đầu và kết thúc tại tổng các đầu mút. Tối đa hàm tuyến tính theo biến thứ nhất trên giao hai khoảng đạt ở một đầu. Mỗi đầu là biên cố định hoặc a trừ biên còn lại. Công thức đầu mút chỉ đổi khi a bằng tổng hai biên. Do đó trên khoảng giữa hai giá trị gốc liên tiếp, mỗi lựa chọn các khoảng hoặc luôn khả thi hoặc luôn bất khả thi ở nội điểm. Giá trị tốt nhất của một lựa chọn khả thi là affine trên khoảng. Cộng qua nhãn, đặt hàng hai có khối lượng 1−a. Lấy max của các hàm affine cho hàm lồi trên khoảng đó nên một đầu mút đạt giá trị ít nhất bằng mọi nội điểm. Tính đóng của ràng buộc đảm bảo nghiệm ở đầu mút. Duyệt các giá trị này rồi tối ưu mỗi cặp ở các điểm gãy hoặc phần bù hoàn tất chứng minh.

Oracle MILP áp biến nhị phân để buộc r=min(x,c) kể cả khi h âm. Trên 128 bài kiểm độc lập, 79 bài mất giá trị khi thay h bằng phần dương. Trên dữ liệu thật ở sáu bộ hiệu chuẩn, chỉ 15 trong 2.746 tiền tố có ít nhất một trọng số âm. Chưa có bằng chứng hiệu ứng lớn trong ứng dụng. Sai số tối ưu khác sai số dự báo. Giả định lớp tích và μ có thể sai. Kiểm thử chỉ áp dụng hai lần hỏi cuối và bước pha cố định.
