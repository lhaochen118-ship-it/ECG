# V14.3 · Adaptive Mean Protection — Khi nào nên giữ kiểm định trung bình?

**Trạng thái** · Hai thiết kế thay thế, chưa chạy benchmark. Đọc [quy ước](../../PROTOCOL.md), [V13.3](../../V13/03_Multi_Model_Generalization/README.md) và phần chuyển từ trung bình của V12 Multi-model. Phải đối chiếu lại V12 trước khi khẳng định phương pháp mới.

## 1. Tại sao cần một đối chứng trung bình đủ mạnh?

V13 ở K=3, top trên 32 bộ, Full đạt 0,025735 trong khi hướng trung bình nằm trong cùng kiểm định chỉ đạt 0,019207. Nếu cho trung bình thiết kế riêng, nó đạt 0,027456 và vượt Full. Với bước đến biên, AnchorMax đạt 0,039021 so với MeanMax 0,036023 nhưng chỉ thắng 12/32 bộ. Trên 6 bộ bổ sung K=100, AnchorMax còn 0,011562 so với MeanMax 0,012658. Mục tiêu là hạn chế tổn thất khi mô hình trung bình đã đủ tốt.

Có ba việc khác nhau. Chứng nhận cải thiện so với F. Chặn phần mất so với MeanMax. Tối đa hóa U trung bình trên nhiều bộ. Làm được một việc chưa đảm bảo hai việc còn lại.

## 2. P0 · Chọn trước nhãn giữa hai chính sách hoàn chỉnh

Đặt M là trung bình đều của K ứng viên. A là AnchorMax của V13, B là MeanMax dùng trọng số mẫu riêng. Trước khi mua nhãn lấy X từ dự đoán công khai. Dùng cùng gate đã có của V13 và duy trì giá gốc. Nếu gate đóng trả F. Nếu mở, chọn đúng một thiết kế và mua 24 nhãn theo thiết kế đó.

Tạo đặc trưng theo từng ca và tổng hợp bằng trung vị, trung bình, phân vị 90% và cực đại. Dùng khoảng cách giữa M và F, độ phân tán quanh M, mức đồng thuận argmax, tỷ lệ mô hình gần trùng, tỷ lệ tầng rủi ro giữa hai luật và số ca hiệu dụng $1/\sum_i p_i^2$. Ví dụ hai thước đo là

$$D=\frac1{2nK}\sum_{ik}\|C_{ik}-M_i\|^2,\qquad
 B=\frac1{2n}\sum_i\|M_i-F_i\|^2.$$

Khi D rất nhỏ, điều chỉnh trọng số khó làm dự đoán khác nhiều. Khi D lớn và B nhỏ, các mô hình có thể triệt tiêu lẫn nhau, cũng có thể chỉ là nhiễu. Học hiệu $\Delta=U_A-U_B$ từ dữ liệu hiệu chuẩn có chạy cặp. Không dùng chênh thật, nhãn chưa hỏi hay trạng thái sau kiểm định làm đặc trưng X.

**Quy tắc đề xuất.** Học $\hat\Delta$ và độ phân tán $\hat\sigma$ của mô hình bỏ từng bộ. Dùng A khi $\hat\Delta-\lambda\hat\sigma>\tau$, còn lại dùng B. Nếu hòa chọn B. Chọn λ trong {0, 0.5, 1} và τ trong {0, c/n, 2c/n} trên hiệu chuẩn. Độ phân tán trên sáu bộ chỉ là cách điều chỉnh thực dụng. Không gọi nó là cận tin cậy. So với lựa chọn hằng A, hằng B, quy tắc chỉ dựa D, và tung đồng xu trước nhãn với tần suất A bằng tần suất trên hiệu chuẩn.

### Mệnh đề M1 · Bảo đảm của bộ chọn trước nhãn

Điều kiện hóa trên lô cố định, lịch sử học độc lập và lựa chọn thiết kế trước khi lấy mẫu. Mỗi chính sách sử dụng cùng α, β và tự thỏa cả hai ràng buộc. Lấy kỳ vọng theo lựa chọn cho cùng hai chặn. Lựa chọn ngẫu nhiên phải độc lập với đồng hồ kiểm định tương lai. Không cần chia đôi α nếu thực sự chỉ chạy một chính sách đã chọn trước. Chạy cả hai, xem nhãn rồi chọn kết quả tốt nhất không thuộc chứng minh này.

Nếu $\mu(X)=E[\Delta\mid X]$ theo phân phối các lô và quy tắc chọn A khi dự báo dương thì phần mất so với bộ chọn biết dấu của μ là $|\mu|1_{\{\text{chọn sai}\}}$. Với quy tắc dùng điểm r, phần mất không vượt $|\mu-r|$ vì hai số trái dấu hoặc bằng 0. Đây là phân tích lợi ích kỳ vọng theo phân phối lô. M1 không bảo đảm U ≥ U của B trên từng lô.

## 3. P1 · Bảo vệ trực tiếp trên cùng đường MeanMax

Thay vì học bộ chọn, giữ đúng lô, gate, đồng hồ, trọng số mẫu, nhãn và bước cuối của B. Đặt H là dự đoán đã được B chấp nhận, $L_B$ là biên **sau khi tăng bước** tính theo tổng. Nếu B không phát hành, giữ F. Nếu B phát hành, tìm P trong bao lồi của F và các C. Bắt buộc H thuộc miền để luôn có phương án quay lại.

Đặt $\Delta_i=P_i-H_i$. Với ca chưa hỏi, mất mát tăng tệ nhất là

$$ c_i(P,H)=\tfrac12(\|P_i\|^2-\|H_i\|^2)-\min_y(P_{iy}-H_{iy}),\qquad C=\sum_{i\in R_t} c_i.$$

Vì hiệu nửa Brier là phần bình phương trừ tọa độ của nhãn thật, ta có $nG(P)\ge nG(H)-C$ với mọi nhãn còn lại. Cho mức dung sai kinh tế ξ theo đơn vị U. Ràng buộc

$$C(P,H)\le\min\{L_B,n\xi\}.$$

**Hệ quả M2.** Trên cùng đường và cùng tiền nhãn, $U(P)\ge U(H)-\xi$. Đồng thời $nG(P)\ge nG(H)-L_B$, nên mọi chuyển G(P)≤0 được bao trong sự kiện hụt biên của B và $(-G(P))_+\le(L_B/n-G(H))_+$. Dùng ngay hai chặn V13. Không áp dụng phép trừ này giữa hai luật lấy mẫu khác nhau. Nếu H giữ F thì không được tự ý mở một chuyển mới từ chứng nhận không phát hành.

**Ví dụ.** Với n=128, $L_B=0.02$ và ξ=0,03/128, chỉ được tiêu tối đa 0,02 đơn vị tổng. Tổn thất U so với H do thay dự đoán bị chặn bởi 0,02/128. Nếu $L_B=0$, chỉ có thể giữ nguyên dự đoán trên các ca còn lại. Thật vậy, $c_i\ge\|P_i-H_i\|^2/2$ do lấy trung bình theo phân phối H. Bảo vệ tuyệt đối mọi nhãn thường triệt tiêu cơ hội thay đổi.

### Chọn P như thế nào?

Lấy phân phối lớp dự báo $\hat r_i$ học trên bộ khác, dùng đầu vào công khai và tiền tố hợp lệ. Tối đa hóa

$$\widehat J(P)=\sum_{i\in R_t}\{\langle\hat r_i,P_i-H_i\rangle-(\|P_i\|^2-\|H_i\|^2)/2\}.$$

Với H cố định, mục tiêu lõm, C lồi vì max của các hàm lồi, miền trọng số là simplex. Có thể dùng solver lồi cho lô nhỏ. Đối chứng không cần thư viện bổ sung là xét các tia $P=H+u(C_k-H)$, $0\le u\le1$. Khi $v_i=C_{ik}-H_i$ thì

$$C(u)=uA+u^2B,\quad A=\sum_i[\langle H_i,v_i\rangle-\min_y v_{iy}]\ge0,\quad B=\tfrac12\sum_i\|v_i\|^2.$$

Với ngân sách b>0, giới hạn u là $\min(1,2b/(A+\sqrt{A^2+4Bb}))$ nếu A+B>0. Nếu b=0 giữ H. Nếu A=B=0 bỏ tia trùng. Phần thưởng dự báo bằng $uD-u^2B$ với $D=\sum_i\langle\hat r_i-H_i,v_i\rangle$. Chiếu D/(2B) lên đoạn hợp lệ nếu B>0. So hết các tia và chọn giá trị tốt nhất kể cả u=0. Kiểm lại C trực tiếp sau khi dựng P. Dùng hệ số lùi nhỏ nếu sát biên. Nếu ràng buộc vi phạm thì trả H. V12 đã có bước chuyển theo tia, nên giá trị nghiên cứu cần kiểm là tối ưu chung nhiều hướng và giới hạn giảm U so với đúng MeanMax.

## 4. Kiểm tra trần lý thuyết trước khi tốn tài nguyên

MeanMax thường tiêu gần hết biên. Trước khi học bộ dự báo, xuất phân phối L_B sau mở rộng, tỷ lệ có b>1e−9, tỷ lệ u tối đa >0,01 và trần cải thiện lý tưởng trên các đường có thể đổi. Khi L_B nhỏ, dùng $C\ge\sum_i\|P_i-H_i\|^2/2$ để suy ra

$$|G(P)-G(H)|\le 2\sqrt{|R_t|\,b}/n.$$

Nếu trần quá nhỏ, báo kết quả giới hạn của P1. P2 có thể thử giữ một phần biên bằng cách dùng H ở mức tối ưu L trước khi tăng bước. Lúc đó M2 chỉ bảo vệ so với H mới. Muốn còn bảo vệ so với MeanMax phải thêm $C(P,H_{\rm Max})\le n\xi$ trên cùng nhãn, cùng chi phí và kiểm tra giao miền khác rỗng. Nếu không có nghiệm, thực hiện MeanMax gốc. Việc quay về phải dựa trên **cùng** chứng nhận đồng thời của mean V13, không ghép hai vốn độc lập sau nhãn.

## 5. Kế hoạch triển khai

~~~text
P0 fit_selector.py học ngoài bộ từ cặp A và B trên calibration
P0 choose.py khóa thiết kế trước callback, ghi hash đầu vào
P1 headroom.py thống kê ngân sách b thực tế và trần có thể cải thiện
P1 transfer.py triển khai tia và solver lồi nhỏ, có phương án trả H
P1 check_transfer.py liệt kê mọi lớp còn lại với n nhỏ
score.py tích hợp đánh giá theo cặp và báo U, Harm, Bad, mất so với B
~~~

- S0 hoán đổi mọi nhãn ẩn và thay bộ sinh tương lai không được đổi quyết định P0. Chọn B hằng phải khớp MeanMax. Chọn A hằng phải khớp AnchorMax. Gate đóng không mua nhãn.
- S1 kiểm C trực tiếp và công thức bậc hai sai dưới 1e−10. Nếu b=0 dự đoán không đổi. Với H cố định nghiệm nhiều hướng phải không kém tia tốt nhất về mục tiêu dự báo sau dung sai solver. Không dùng điều đó để suy ra gain thật.
- S2 trên từng đường P1, kiểm U(P)≥U(B)−ξ−1e−10, checksum chỉ số trùng B và tiền nhãn giống nhau. Chèn chính sách cố tình đổi ca để chắc rằng kiểm thử phát hiện.
- P0 chính so với MeanMax ở K=100 top. Báo K=3, random, peer, từng họ và bỏ OSULeaf. P1 tách riêng so MeanMax và chuyển tia V12 trên cùng đường. Chốt ξ trong {0, c/n, 2c/n} theo mục đích, chọn trước khi đánh giá. Báo tỷ lệ thực sự rời H.
- Nếu P0 chỉ học chọn B, kiểm độ phân tán dự báo và chi phí bỏ lỡ A. Nếu P1 ít thay đổi, báo độ chặt của chặn. Không tự giảm yêu cầu rủi ro để tạo cải thiện.

**Lệnh giao việc cho chat mới** — Tách P0 và P1 vào hai nhóm thí nghiệm. Tính headroom của MeanMax trước. Dựng phản ví dụ chọn sau nhãn rồi kiểm M1, M2 bằng lô nhỏ. Không gộp hai chính sách nếu chưa có chứng minh và thư mục kết hợp riêng.
