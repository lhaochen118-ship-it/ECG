# Hợp đồng toán học và quy trình thực nghiệm chung

**Đọc trước khi sửa mã.** ECG ở đây chỉ bài toán quyết định thay dự đoán trên một lô cố định. Không suy diễn thành bài toán chẩn đoán y tế. Các con số là giá trị theo mất mát Brier, không phải tỷ lệ phân loại đúng, tiền mặt hoặc xác suất bài được nhận.

## 1. Mua nhãn đồng thời làm mất cơ hội

Có n=128 ca, F là dự đoán cũ, C là dự đoán đề xuất. Cả hai là vector xác suất cùng thứ tự lớp. Nhãn thật y cố định nhưng chưa biết. Khi mua nhãn, ca đó được giải quyết và rời lô. Sau t nhãn còn tập $R_t$. Mỗi chính sách phải được chấm trên phần còn lại của chính nó. Dùng n gốc làm mẫu số để hai chính sách có thể so sánh.

$$
\ell(P,y)=\tfrac12\|P-e_y\|_2^2,\qquad
G=\frac1n\sum_{i\in R_t}[\ell(F_i,y_i)-\ell(P_i,y_i)],\qquad U=G-ct/n.
$$

Mốc giữ nguyên từ đầu có U=0. Giữ nguyên sau khi hỏi 24 nhãn ở giá c=0,03 có U=−0,005625. Nếu phần giảm mất mát trên 104 ca còn lại cộng lại được 0,64 thì G=0,005 và U=−0,000625. Dự đoán tốt hơn vẫn chưa hòa vốn. Giá 0,003 là kiểm tra độ nhạy. Báo cáo riêng chi phí tính toán vì công thức chưa trừ huấn luyện và inference.

### Từ hai sang nhiều mô hình

Đặt $v_{ik}=C_{ik}-F_i$, $q_{ik}=\|v_{ik}\|^2/2$ và $d_{ik}=\langle e_{y_i}-F_i,v_{ik}\rangle-q_{ik}$. Ký hiệu D và Q là tổng d và q trên phần còn lại. Q công khai, D bị ẩn. Khai triển bình phương cho P=F+s(C−F) cho ta

$$nG=s[D+(1-s)Q].$$

Ví dụ D=−0,2 và Q=1, thay hẳn mất 0,2 đơn vị tổng, còn s=0,4 cho +0,16. Đây là lý do phải có đối chứng pha một phần. Với K ứng viên, đặt $x_k\ge0$, $\sum x_k\le1$ và dùng phần dư cho F. Cùng một x cho mọi ca còn lại.

$$B_{kl}=\tfrac12\sum_{i\in R_t}\langle v_{ik},v_{il}\rangle,\quad
 nG=x^\top(D+Q)-x^\top Bx.$$

B là Gram nửa xác định dương. Khi K=1, B=Q. Với kênh trung bình M, trọng số x₀ của M phải được phân lại thành x₀/K cho từng mô hình. Không huấn luyện thêm mô hình bằng nhãn đã mua.

## 2. Hai loại rủi ro và đồng hồ lấy mẫu

$$\Pr(\text{chuyển},G\le0)\le\alpha=0.01,\qquad
 \mathbb E[(-G)_+]\le\beta=0.00005.$$

Xác suất trên ngẫu nhiên kiểm định và đồng xu hành động nếu có, với lô cố định. Hai chặn không bảo vệ chi phí nhãn, xác suất có điều kiện đã chuyển, từng nhóm con, tương lai hay nhiều lô cùng lúc. Thực nghiệm đếm Bad nếu đã chuyển và G≤10⁻¹², đồng thời báo cáo Harm trung bình không điều kiện. Báo thêm tỷ lệ chuyển, số sự kiện và mức hại khi có sự kiện. Nếu không có sự kiện, mức hại có điều kiện để NA.

Ở lượt j lấy theo $w_i/H_j$ với $H_j$ là tổng w còn lại. Với w cố định, sắp xếp đồng hồ Exp(1)/w là cách mô phỏng không hoàn lại. Cùng đồng hồ khi w khác không đồng nghĩa cùng nhãn. Nếu đổi luật sau mỗi nhãn, có thể dùng các bộ đồng hồ mới độc lập cho từng lượt. Không dùng thứ tự tương lai để ra quyết định.

Chọn $\rho\in\{0,1\}$ và stake $\eta_k>0$ để $1+\eta_k(d_{ik}(y)+\rho q_{ik})/w_i>0$ cho mọi lớp. Đặt $Q_{j-1,k}$ là tổng trước lượt j và

$$ A_{jk}=H_j/\eta_k+\sum_{l=j}^t d_{I_l k}+\rho Q_{j-1,k},\quad
 W_{tk}(r)=\prod_{j=1}^t\frac{1+\eta_k(d_{I_j k}+\rho q_{I_j k})/w_{I_j}}{(\eta_k/H_j)(A_{jk}+r)}.$$

Thế r bằng D còn lại thì hậu tố cộng r khôi phục tổng trước lượt j. Mẫu số bằng kỳ vọng tử và các thừa số cũ bất biến. Vốn dương có kỳ vọng 1 ngay cả khi dừng hữu hạn theo tiền tố. Đây là công cụ chứng minh. Agent chỉ tính $a_k=\log W_{tk}(0)$, $L_k=\sum_j A_{jk}^{-1}$ và $z_k=1/L_k$ sau ít nhất một nhãn. Hướng lấy mẫu thích nghi cần hiệu chỉnh riêng. Không sửa stake quá khứ bằng thông tin tương lai.

## 3. Điều kiện so sánh công bằng

1. Lưu mã băm dữ liệu, danh sách nhóm, seed, thứ tự cột lớp, giá, ngân sách, mức rủi ro, gate và phiên bản code trước khi chấm. Lấy public features và bóc tách phần chấm nhãn ẩn. Nạp từ dự đoán đã có khi có thể.
2. Dùng cùng lô, mô hình, chế độ, phép chia, ngân sách và đồng hồ cho từng cặp. Để cô lập solver phải giữ trùng từng chỉ số và nhãn theo đường. Nếu khác luật lấy mẫu, báo mức trùng chỉ số và mô tả đó là so sánh cả chính sách. Đối chứng giữ nguyên có U=0 luôn xuất hiện.
3. Phân biệt top 128 bất đồng với 128 ngẫu nhiên, peer với up, từng model nền, giá và K. Peer dùng hai tập huấn luyện rời nhau cùng số nhóm, không suy ra năng lực thực sự bằng nhau. Up cho C nhiều nhóm hơn. Không cộng các tập con lồng nhau.
4. Trung bình theo đường trong từng ô, cân bằng theo split, họ mô hình và regime trong từng bộ. Lấy hiệu từng bộ rồi trung bình đều. Báo CI percentile theo bộ, seed 437, 50.000 lần, số thắng/hòa/thua, trung vị và bỏ lần lượt từng bộ. Khi nhiều bộ cùng họ, bổ sung bootstrap theo họ. Không dùng hàng chục nghìn đường như hàng chục nghìn bộ độc lập.
5. Khóa một đối chiếu chính trước mỗi panel mới. Các tệp từng chấm hoặc được xem trong báo cáo đã là dữ liệu phát triển cho nghiên cứu tiếp. Khi kiểm nhiều giả thuyết xác nhận cùng lúc, định nghĩa family và hiệu chỉnh Holm. Chênh lệch gần 0 báo số tuyệt đối. Không chia cho baseline âm hoặc sát 0.

## 4. Trạng thái kết quả cho mọi hướng

| Trạng thái | Cách quyết định |
|---|---|
| BLOCKED | Sai log vốn, lộ nhãn, sai mẫu số, lệch nhóm, vi phạm điều kiện định lý. Lưu phản ví dụ tối thiểu, sửa và chạy lại phần bị ảnh hưởng trước khi đánh giá ý tưởng. |
| SUPPORTED | Kiểm tra kỹ thuật đạt, chênh lệch chính có cận dưới dương trên panel chốt trước, đáp ứng giới hạn rủi ro và các điều kiện riêng. Chỉ phát biểu trong phạm vi đã thử. |
| RETRY | CI cắt 0, giảm nhẹ, hiệu quả theo phân nhóm, hoặc phụ thuộc một bộ. Giữ kết quả gốc, thử thay đổi một thành phần, ghi kết quả mới là thăm dò. |
| STOP VARIANT | Chỉ ngừng biến thể khi kiểm toán và tái lập độc lập vẫn cho kết quả xấu đáng kể ở các thiết lập phù hợp, hoặc có phản ví dụ toán học bác bỏ đúng mệnh đề đó. Không phủ định cả hướng. |

Ngưỡng tác động thực tế cần chốt trước bằng đơn vị U, không suy ra từ p-value. Ví dụ mức tiết kiệm tương đương một nhãn ở giá chính là 0,03/128. Nếu muốn phát biểu không thua, chốt biên trước và kiểm cận dưới trên −biên. CI chứa 0 chưa đủ để phát biểu tương đương.

## 5. Đầu ra tối thiểu của một lần chạy

- protocol.md, config.json, hashes.sha256, versions.txt, stdout.log, test_results.json.
- paired.csv lưu task, family, regime, split, batch, K, seed, arm, gate, T, release, gain, cost, net, bad, harm, margin, gap và thời gian. Lưu ID đường cùng checksum danh sách chỉ số để kiểm tra ghép cặp. Không đưa nhãn ẩn vào trạng thái chính sách.
- by_task.csv, contrasts.csv, leave_one_out.csv, report_vi.md, limitations.md và next.md. Giữ đường cũ ở thư mục đọc riêng. Bản kết hợp dùng tên ghép và giao thức mới.
