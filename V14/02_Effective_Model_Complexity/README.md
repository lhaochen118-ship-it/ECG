# V14.2 · Effective Model Complexity — Có thể kiểm định ít hướng hơn số mô hình không?

**Ưu tiên nghiên cứu đầu tiên.** Đây là đề xuất toán học và thiết kế thí nghiệm. Chưa có kết quả benchmark V14. Đọc [quy ước](../../PROTOCOL.md), [kết quả và công thức V13.3](../../V13/03_Multi_Model_Generalization/README.md) và [bản thảo](../../V13/03_Multi_Model_Generalization/paper.tex).

## 1. Phát biểu đúng câu hỏi

Ở K=100, V13 Full thắng Grid trên trung bình của sáu bộ bổ sung nhưng MeanMax vẫn đạt 0,012658 so với 0,011562 của AnchorMax. Tối ưu tốt hơn một hàm mục tiêu không đảm bảo thiết kế kiểm định tốt hơn. Nếu 100 mô hình chỉ cho 5 kiểu dự đoán gần nhau, ta muốn dành bằng chứng cho 5 hướng đó. Cần tách ba câu hỏi.

| Đại lượng | Câu hỏi | Điều chưa được suy ra |
|---|---|---|
| Kênh bằng chứng J | Cần bao nhiêu quá trình vốn để chứng nhận một quyết định? | Ít kênh không tự làm giảm số nhãn |
| Độ sai khác dự đoán | Mất bao nhiêu nếu thay một ứng viên bằng đại diện? | Chặn mất mát thật không đồng nghĩa chặn sai số L của V13 |
| Chi phí tính toán | Có thể tránh Gram K×K không? | Tăng tốc solver không phải bằng chứng tiết kiệm nhãn |

**Ví dụ.** Có 50 bản sao A, 49 bản sao B và một C khác. Với ba đại diện và tổng prior bảo toàn theo nhóm, thu gọn chính xác. Nếu C là trung điểm của A và B thì chỉ hai đỉnh đủ sinh mọi dự đoán. Tuy nhiên vốn của kiểm định trực tiếp C có thể khác vốn của A, B phối hợp. Không xóa kênh C rồi tuyên bố giữ nguyên mọi chứng nhận.

## 2. Hình học quan sát được trước nhãn

Trải phẳng các dự đoán theo thứ tự ca và lớp. Đặt $v_k=\operatorname{vec}(C_k-F)/\sqrt{2n}$, $V=[v_1,\ldots,v_K]$. Khi đó $\|v_k\|_2\le1$ và $d_{kl}=\|v_k-v_l\|_2$. Không dùng nhãn khi lập V. Tính SVD $V=U\Sigma R^\top$ và biến đổi trực giao $P_r=U_rU_r^\top$.

- Hạng đại số là số giá trị kỳ dị khác 0 trong toán học. Nếu dùng ngưỡng số, ghi rõ sai số đo trực tiếp.
- Stable rank $r_s=\sum_j\sigma_j^2/\sigma_1^2$ đo mức tập trung năng lượng. Quy ước bằng 0 nếu V=0.
- Với phép cắt r, dùng $\delta_r=\max_k\|(I-P_r)v_k\|_2$ thay vì chỉ báo tỷ lệ năng lượng đã giữ. Một ứng viên hiếm có thể nằm hoàn toàn trong phần bị cắt.

**Phản ví dụ bắt buộc.** Lấy m cột giống hướng a, một cột b vuông góc, cùng chuẩn khác 0. Stable rank là $1+1/m$ nhưng bỏ chiều thứ hai làm mất toàn bộ b. Có thể hiện thực bằng F nhị phân (0,5, 0,5) trên hai ca. A thay đổi riêng ca đầu thành (1,0), B thay đổi riêng ca hai. Nhãn thật có thể chỉ ưu tiên B. Do đó cấm thay log K bằng log stable-rank trong mã V13 nếu chưa chứng minh điều kiện bổ sung.

## 3. Mệnh đề E1 · Số đại diện có chặn theo chiều và độ phân giải

Chọn ε>0. Trong không gian chiếu r chiều, thêm điểm xa nhất so với tập tâm hiện tại chừng nào khoảng cách lớn nhất còn lớn hơn ε. Khởi đầu bằng một ứng viên cố định theo hash. Mỗi tâm là một cột gốc, dùng chính dự đoán gốc khi kiểm định. Gọi g(k) là tâm gần k nhất. Khi hòa dùng hash, không dựa trên nhãn hoặc thứ tự file.

$$J\le \min\{K,(1+2/\varepsilon)^r\},\qquad
 \|v_k-v_{g(k)}\|_2\le\sqrt{\varepsilon^2+4\delta_r^2}=:R.$$

**Chứng minh.** Tâm chiếu thuộc quả cầu đơn vị. Các quả cầu mở bán kính ε/2 quanh tâm đôi một rời nhau và nằm trong quả cầu bán kính 1+ε/2. So thể tích trong r chiều cho bất đẳng thức đầu. Khi r=0 lấy một tâm. Sai số chiếu không quá ε, hai phần dư có tổng chuẩn không quá 2δ. Hai không gian trực giao nên cộng bình phương. Có thể siết bằng khoảng cách thực đo tới tâm và cận đường kính 1 của tập dự đoán. Nếu giới hạn J trước khi đủ phủ, phải dùng bán kính thực, không dùng ε mục tiêu.

Với prior đều trên J kênh, chi phí log tại một đỉnh là $\log J\le\min(\log K,r\log(1+2/\varepsilon))$. Với một anchor riêng chiếm 1/2 thì phí tại đỉnh ứng viên là $\log(2J)$. Đây là chi phí trong chứng nhận của **bài toán đã nén**. Các A, z, w có thể thay đổi khi nén nên chưa thể kết luận L tăng. Với r lớn, chặn thể tích có thể vô dụng. Luôn ghi J thực.

## 4. Mệnh đề E2 · Chuyển bảo đảm từ đại diện sang mô hình gốc

Với khối lượng $x_k\ge0$, $s=\sum x_k\le1$, đặt $m_j=\sum_{g(k)=j}x_k$. Gọi P là dự đoán gốc và H là dự đoán dùng tâm, cùng khối lượng giữ F. Từ bất đẳng thức tam giác,

$$\|\operatorname{vec}(P-H)\|_2/\sqrt{2n}\le\sum_k x_k\|v_k-v_{g(k)}\|\le sR.$$

Trên simplex xác suất, gradient nửa Brier có chuẩn tối đa $\sqrt2$. Cauchy–Schwarz trên các ca còn lại cho

$$ |G(P)-G(H)|\le 2sR\sqrt{|R_t|/n}.$$

Đây là chặn đối xứng. Khi triển khai, dùng phiên bản **một phía theo từng ca**, thường chặt hơn. Viết $a_i=(\|P_i\|^2-\|H_i\|^2)/2$ và $\Delta_i=P_i-H_i$.

$$C(P,H)=\sum_{i\in R_t}\{a_i-\min_y\Delta_{iy}\},\qquad nG(P)\ge nG(H)-C(P,H).$$

Vì $\ell(P_i,y)-\ell(H_i,y)=a_i-\Delta_{iy}$, cực đại theo nhãn ở mỗi ca đúng bằng số hạng trong tổng. C là tổng, không chia n hai lần. C không âm vì trung bình sai khác mất mát theo nhãn phân phối H bằng $\|\Delta_i\|^2/2$. Tính C chỉ cần dự đoán công khai và mặt nạ còn lại.

**Hệ quả.** Nếu $L_J(m)$ là chứng nhận đồng thời trên các tâm thì $L_{\rm tr}(x)=L_J(m)-C(P,H)$ hợp lệ cho P. Sự kiện hụt biên của P kéo theo sự kiện tương ứng của H, phần hụt dương của P bị chặn bởi phần hụt của H. Khi s>0, m có tổng s nên khác 0. Nếu L trừ phí chuyển không âm, giữ cả hai bảo đảm V13. Lập luận này dùng cùng lô, cùng đường lấy mẫu và cùng tập còn lại. Không được áp cho H được kiểm định trên một lô khác.

**Giới hạn cần ghi vào paper.** Nếu chỉ tối đa hóa $L_{\rm tr}$ và mọi tâm là ứng viên có thể triển khai, chọn P=H tại m cho C=0. Vì vậy giải nén không tự tạo cực đại chứng nhận cao hơn. Muốn di chuyển khỏi tâm phải có mục tiêu thứ hai, chẳng hạn tối đa lợi ích dự báo dưới ràng buộc $C(P,H)\le L_J(m)$. Cố định m và H để C là hàm lồi theo P. Không tuyên bố lồi đồng thời khi thay cả H.

## 5. Ba thí nghiệm phân rã

### P0 · Tìm phản ví dụ và kiểm định lý

Tạo dữ liệu nhị phân nhỏ với n=2–8, liệt kê nhãn thật bằng mọi chuỗi nhị phân. Dùng K≤6 cho kiểm tra trực tiếp và K=100 cho trường hợp nhân bản. Dựng bốn họ gồm bản sao, gần trùng, hướng hiếm vuông góc và mọi mô hình trùng F. Kiểm riêng mệnh đề hình học, chứng nhận và hiệu quả. Các ví dụ nhỏ dùng hàm thuần, không sửa hằng N trong V13 để ép chạy API.

### P1 · Nén kênh, cố định đường hỏi

~~~text
Đóng băng gate, w, đồng hồ, anchor nếu có và stake từ bank V13 gốc
Lập V, SVD và tâm từ toàn bộ dự đoán trước nhãn
Lấy đúng I từ V13. Xác minh label callback chỉ đọc I
Giữ a,z,Q và ma trận con B trên các tâm, gán prior đều
Giải max L_J, kiểm gap rồi chấm riêng bước đến biên
Ghi J, R, delta, log J, U, L/n, bad, harm, thời gian và bộ nhớ
~~~

Với anchor, giữ mean của bank gốc thay vì tính lại mean trên J tâm. Nếu stake cũ hợp lệ cho mọi k thì cũng hợp lệ trên tập con. Khi bỏ prior một số kênh phải tính lại b của V13 từ a,z và prior mới. Không xóa trực tiếp các tọa độ của b rồi giữ nguyên. Đối chứng gồm Full, Grid, MeanMax, AnchorMax, J tâm ngẫu nhiên cùng số lượng, chọn xa nhất trong không gian gốc, chỉ loại bản trùng và oracle đánh giá ngoại tuyến. Không chọn oracle bằng nhãn rồi cho vào bảng chính sách hợp lệ.

### P2 · Nén cả thiết kế và chuyển ngược

Tách hai thay đổi. P2a tính lại w và stake trên J tâm trước khi lấy nhãn, báo thay đổi chỉ số. P2b giữ m cố định và tối ưu dự báo trong các nhóm với ngân sách C. Dùng dự báo lớp học ngoài bộ để tạo mục tiêu, kiểm lại C sau tối ưu, nếu sai số số học trả về H. Chỉ chạy P2b trên đường của H. Nếu bước đến biên đã tiêu hết L, báo tỷ lệ không còn dư và thử nghiệm trước khi tăng tới biên.

## 6. Mã, tham số và điều kiện quyết định

| Tệp đề xuất | Kiểm thử bắt buộc |
|---|---|
| geometry.py | Khoảng cách qua Gram khớp trực tiếp 1e−10. Với V=0 trả J=1, không NaN |
| cover.py | Mọi k có tâm, không trùng tâm, khoảng cách chiếu ≤ε+1e−10 khi không giới hạn J. Kiểm J trong miền log |
| compress.py | ε=0 với cột riêng biệt và chiếu đầy đủ khôi phục bank. Để kiểm nhân bản phải giữ prior nhóm như V14.1 |
| transfer.py | Liệt kê toàn bộ nhãn và mask nhỏ. Mọi chênh nG không vượt C+1e−10. P=H cho C=0 |
| solver.py | So nghiệm nén với brute force hữu hạn. Kiểm tổng m=s. Nếu tối ưu dự báo thất bại quay về H |
| profile.py | Đo riêng SVD, chọn tâm, Gram, tối ưu và tổng. Benchmark có và không lưu Gram gốc, báo peak RAM |

Chốt r trong {1,2,4,8,16,đầy đủ} cắt theo kích thước, ε trong {0,01, 0,03, 0,10} trên hiệu chuẩn, không dùng sáu bộ đã xem để chọn cặp. Với ε=0 chỉ dùng cho phép thử đồng nhất. Đánh giá K=100 top trước, rồi K khác, peer và random. Báo U so AnchorMax, MeanMax và tâm ngẫu nhiên ở cùng J. Gợi ý tiêu chí ứng dụng chốt trước là J≤K/4 và cận dưới hiệu U so AnchorMax trên −0,03/128. Đây là biên đề xuất tương đương một nhãn, chưa phải kết quả. Nếu muốn tuyên bố tiết kiệm nhãn, cần đường cong cùng mục tiêu U và rủi ro ở nhiều ngân sách. Khi gate V13 đóng, giữ cả các đường có U=0.

**Quyết định tiếp theo.** J nhỏ nhưng U giảm mạnh thì kiểm bán kính, thiệt hại do bỏ hướng hiếm và thay đổi prior. Nếu P1 kém nhưng P2a tốt, lợi ích đến từ phân phối lấy mẫu. Nếu chỉ nhanh hơn ở solver mà tổng thời gian tăng, thử tính khoảng cách tới tâm theo từng khối, không lưu Gram K×K. Giữ kết quả âm và đánh dấu RETRY.

**Lệnh giao việc cho chat mới** — Chạy check_examples.py, sau đó viết P0 với liệt kê nhãn và mặt nạ. Chứng minh lại E1, E2 và trường hợp giải nén không thể tăng L. Chỉ mở P1 khi P0 qua. Chưa ghép V14.1 hoặc V14.3.
