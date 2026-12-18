# Ghi chú toán và kiểm toán · V13.1

## Ngẫu nhiên hóa sau khi đổi phân phối

Giữ một tiền tố đã chạm lần hỏi cuối. Ký hiệu π là phân phối gốc, p là phân phối sẽ hỏi và cᵢᵧ = πᵢ exp(mᵢᵧ) tính trước khi biết lớp y. Hiệu chỉnh của việc thay chỉ số là log(πᵢ/pᵢ). Sau khi hỏi, nếu biên âm, dùng đồng xu xác suất exp(biên đã hiệu chỉnh). Khi trúng, nhân vốn với nghịch đảo xác suất đó và dùng mức pha thấp nhất. Khi trượt, không chuyển và đặt vốn bằng 0. Biên dương thì dùng bước lớn nhất như V12. Mỗi nhân tử ngẫu nhiên sau quan sát có kỳ vọng 1. Chỉ dùng đồng xu tại trần cuối, sau mọi quyết định dừng trước đó.

Khối lượng chuyển theo chỉ số là rᵢ(y)=min(pᵢ,cᵢᵧ). Dưới π, mọi đồng xu nhân vốn có trung bình có điều kiện ≤ 1 sau khi hỏi i đều cho khối lượng ≤ min(πᵢ,cᵢᵧ), do Markov. UniformCoin đạt chặn này cho từng lớp. Chặn chỉ áp dụng với cùng chứng nhận và tiền tố. Một kiểm định khác hoặc một phân phối khác có thể vượt nó.

Flow chỉ rút khối lượng từ những i có maxᵧ cᵢᵧ < πᵢ. Pha trộn về π để khống chế KL vẫn giữ pᵢ ≥ maxᵧ cᵢᵧ tại nguồn. Vì thế ở nguồn, đồng xu sau hiệu chỉnh giữ nguyên cả khối lượng và bước tối thiểu. Ở đích j, min(pⱼ,cⱼᵧ) không giảm, nên với mọi cách gán nhãn, mức tăng xác suất chuyển chính xác là E = ∑(rᵢ−πᵢ)₊. Kiểm tra đồng nhất này trên từng ô. Không suy ra U tăng khi tỷ lệ pha hoặc ca bị loại khác đi.

## Phân bổ

Dự báo rời rạc C cho hàm mục tiêu ∑ᵢᵧ Cᵢᵧ min(pᵢ,cᵢᵧ). Đây là tổng hàm lõm tuyến tính từng khúc, độ dốc trên đoạn là tổng C của những lớp có trần cao hơn đoạn đó. Với nguồn đã chọn, phần rút ra có độ dốc 0. Sắp giảm dần độ dốc của đoạn nhận và lấp đầy theo thứ tự cho nghiệm tối ưu trên miền chuyển này trước khi co KL. Đổi một lượng nhỏ từ đoạn có độ dốc thấp sang đoạn có độ dốc cao luôn không giảm mục tiêu. Giới hạn 4π và 0,05π chặn tỷ lệ. Co về π theo t=min(1,0,05/KL) hợp lệ bởi tính lồi. Không khẳng định tối ưu sau khi co hoặc tối ưu U. 60 bài LP độc lập kiểm trường hợp không co.

## Tách tác dụng của đổi chỉ số

Đồng xu chiếu cắt khối lượng tại π, giữ nguyên bước tại chỉ số được chuyển. Vì hỏi trong mọi trường hợp, phí nhãn không đổi. Phần không thể tái tạo có giá trị R=∑(rᵢ−πᵢ)₊Gᵢ(sᵢ), |R|≤ E(128−T)/128. Phần chung là ∑min(rᵢ,πᵢ)Gᵢ(sᵢ) trừ giá trị UniformCoin. Strict chỉ nhận thêm ở nơi những lớp đã được chuyển chắc chắn đều giữ được s=1. Lớp cần đồng xu tiếp tục nhận bước tối thiểu. Vậy phần chung Strict bằng 0. Với Flow phần chung có thể âm. Đánh giá trực tiếp bằng E và R tránh nhầm tần suất chuyển với lợi ích.

Trên lô có Q=0, F=C trên phần còn lại nên G=0. Dùng s=1 khi đồng xu cho phép. Số học dùng cận dương nhỏ trong mẫu của công thức bước. Sai số gần ngưỡng được tính vào Bad theo quy ước chung.

## Hai giới hạn rủi ro

Gọi W là vốn thật sau hiệu chỉnh, kể cả đồng xu. Điều kiện để chuyển cho log W(0) ≥ h−(1−s)LQ. Với D là tổng ẩn trên phần còn lại, tính lồi của −log cho log W(D) ≥ log W(0)−LD. Nếu G≤0 thì log W(D) ≥ h+Lx với x=−D−(1−s)Q≥0. Do h≥log(1/α), xác suất chuyển bất lợi ≤α bởi Markov. Do x exp(−Lx)≤1/(eL) và h≥−1−log(nβL), ta có (−G)₊=sx/n ≤ βW(D) khi chuyển. Kỳ vọng vốn bằng 1 với dừng hữu hạn nên kỳ vọng hại ≤β. Không đảm bảo lợi ích sau phí hoặc rủi ro có điều kiện đã chuyển.

## Giới hạn về tính mới

[Ramdas và Manole](https://arxiv.org/abs/2304.02611) đã nghiên cứu ngẫu nhiên hóa bất đẳng thức Markov. [Zrnic và Candès](https://proceedings.mlr.press/v235/zrnic24a.html) nghiên cứu suy luận khi chủ động chọn nhãn. Chưa có căn cứ tuyên bố mới cho đồng xu, ý tưởng lấy mẫu chủ động hay thuật toán tối ưu tỷ số. Phần cần đối chiếu sâu hơn là giới hạn khối lượng theo chỉ số khi hỏi nhãn loại chính ca đó khỏi tập hưởng lợi, cùng việc tách bước pha và hai giới hạn rủi ro.

## P2 · Đẳng thức tương tác tại một lần rút

Ký hiệu J(p,u) là kỳ vọng theo dự báo của log((uᵢ+dᵢ)/(pᵢ∑u)). Xét hiệu tương tác khi thay đồng thời hai thành phần,

$$I=J(p,v)-J(π,v)-J(p,u)+J(π,u)
=\sum_i(p_i-π_i)\log\frac{g_i(v_i)}{g_i(u_i)}.$$

Các số hạng entropy triệt tiêu theo từng p. Hai hằng số chuẩn hóa triệt tiêu do tổng p và π cùng bằng 1. Phát biểu cũng đúng khi thay mẫu số ∑u bằng một hằng dương phụ thuộc u và tổng thật của lô, với cùng phân phối dự báo ở cả bốn ô.

Đặt zᵢ tỉ lệ với πᵢgᵢ(vᵢ)/gᵢ(uᵢ) và p=(1−λ)π+λz. Khi đó

$$I=λ\{D_{KL}(z\Vert π)+D_{KL}(π\Vert z)\}\ge0.$$

Chứng minh bằng cách thay log tỷ số bằng log(zᵢ/πᵢ) cộng một hằng số. Với λ>0 đẳng thức bằng 0 khi và chỉ khi tỷ số không đổi. Hệ quả khác là z tối đa hóa I−KL(p‖π) trên simplex, vì mục tiêu bằng hằng số trừ KL(p‖z). Đây là lý do chọn Relative khi muốn hạn chế đổi phân phối. Kiểm tra độc lập bằng tổng trực tiếp trên 3.456 tổ hợp ô và s ở bước đầu, sai số tối đa 8,89×10⁻¹⁶. Mỗi ô thuộc ET hoặc RF, up, gate hoạt động. Chỉ đúng cho tương tác log dưới dự báo cục bộ, không suy ra J tăng riêng lẻ, không chặn U sau nhiều bước, không biến tương tác U thăm dò thành bằng chứng xác nhận. Đẳng thức được ghi nhận sau khi đã xem bảng P2.
