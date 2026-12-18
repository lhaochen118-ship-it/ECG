# ECG · Bắt đầu từ đây khi chuyển khung chat
**Quy tắc chung** · Đọc [AGENTS.md](AGENTS.md) trước khi tiếp tục bất kỳ hướng nào.

Cập nhật 18/12/2026 · Repo [lhaochen118-ship-it/ECG](https://github.com/lhaochen118-ship-it/ECG/tree/V14) · Chọn nhánh **V14**. Nhánh này kế thừa từ research/v12-multi-model-generalization tại 1199d90415b88e3c8d56c1ec712f897cf3376e65. Các thư mục V13 và V14 chứa hồ sơ từng hướng cùng các lượt đã triển khai. Không suy ra phiên bản từ những tệp lịch sử khác ở gốc repo.

## 1. Chọn đúng hướng

[Ba hướng V13](V13/README.md) và [ba ý tưởng V14](V14/README.md) có số thứ tự riêng. Khi yêu cầu chạy hãy ghi đầy đủ mã, chẳng hạn V13.2 hay V14.2. Mỗi lần tập trung một hướng. Nếu chưa có ưu tiên khác, đề xuất **V14.2 P0**.

| Mã | Đọc tiếp | Trạng thái và việc đầu tiên |
|---|---|---|
| V13.1 | [Adaptive Sampling](V13/01_Adaptive_Sampling/README.md) | [Kết quả V13.1](V13/01_Adaptive_Sampling/round_16/report_vi.md) · 22/25 bộ mới thắng đối chứng tĩnh. Đọc next.md trước lượt mới |
| V13.2 | [Optimal Switching Policy](V13/02_Optimal_Switching_Policy/README.md) | Kết quả V12. Làm V13 bằng cách học tách chéo thời điểm dừng |
| V13.3 | [Multi-model Generalization](V13/03_Multi_Model_Generalization/README.md) | Đã có thực nghiệm V13. Rà lại đối chứng MeanMax rồi chuyển sang V14 |
| V14.1 | [Diversity-Aware Evidence Allocation](V14/01_Diversity_Aware_Evidence_Allocation/README.md) | Đề xuất mới. Kiểm bất biến khi nhân bản dự đoán |
| V14.2 | [Effective Model Complexity](V14/02_Effective_Model_Complexity/README.md) | Đề xuất mới. Kiểm số tâm đại diện và chặn sai số khi nén |
| V14.3 | [Adaptive Mean Protection](V14/03_Adaptive_Mean_Protection/README.md) | Đề xuất mới. Tính ngân sách còn lại của trung bình sau mở rộng bước |

## 2. Tóm tắt dự án trong một phút

Đã có dự đoán từ nhiều mô hình. Mỗi nhãn được mua cho biết thêm bằng chứng, đồng thời loại một ca khỏi phần có thể hưởng lợi. Quyết định cuối áp dụng cho những ca còn lại. Cần đo lợi ích sau phí và giữ hai giới hạn cho xác suất chuyển bất lợi cùng kỳ vọng mức hại. Đọc [PROTOCOL.md](PROTOCOL.md) trước khi thay công thức. Phát biểu toán học chỉ cho quy trình trên lô cố định và giả định đã nêu.

V13.3 đã chứng minh tính lõm của chứng nhận cho trọng số pha trộn. Giữa các cách tìm kiếm dùng cùng nhãn, tối ưu liên tục có tín hiệu mạnh. Khó khăn còn lại là trung bình đều có thể dùng một cuộc kiểm định chuyên biệt hiệu quả hơn. Cần so cùng điều kiện mở rộng bước. Đừng dùng con số 38/38 thắng lưới để tuyên bố đã thắng trung bình.

## 3. Khởi động không cần dữ liệu

~~~bash
git clone --branch V14 --single-branch https://github.com/lhaochen118-ship-it/ECG.git
cd ECG
python check_examples.py
~~~

Nếu đang mở đúng nhánh rồi thì chỉ cần lệnh cuối. [check_examples.py](check_examples.py) dùng thư viện chuẩn Python và không cần tài khoản. Kỳ vọng PASS cho sampling, switching, margin, duplicate, cover, transfer và 320 trường hợp chuyển nhị phân. Đây là phép thử minh họa công thức, không phải kiểm chứng toàn bộ định lý hay kết quả hiệu năng.

Đọc README của hướng đã chọn và báo cáo gốc đi kèm. Với V14 đọc thêm [REPORT_V13_VI.md](V13/03_Multi_Model_Generalization/REPORT_V13_VI.md), [SPEC_V13.md](V13/03_Multi_Model_Generalization/SPEC_V13.md) và [paper.tex](V13/03_Multi_Model_Generalization/paper.tex). Đường dẫn code/, logs/, pools/ trong các đặc tả cũ tính từ thư mục giải nén của đúng phiên bản.

## 4. Tìm đúng gói để chạy thật

Các hồ sơ, báo cáo, đặc tả và ví dụ nhỏ đã có trên nhánh. Gói thực thi có dự đoán và dữ liệu lịch sử được lưu riêng. Trong khung chat cùng tài khoản, tìm đúng tên bên dưới trong thư viện tệp. Không nhầm với các notebook có tên gần giống. Không cần đưa khóa truy cập vào tin nhắn hay commit.

| Công việc | Tên tệp ZIP cần tìm | Nhánh lưu nguồn dữ liệu lịch sử |
|---|---|---|
| V13.1 | ECG_V12_Adaptive_Sampling.zip | [research/v12-adaptive-sampling](https://github.com/lhaochen118-ship-it/ECG/tree/research/v12-adaptive-sampling) |
| V13.2 | ECG_V12_Optimal_Switching_Policy.zip | [research/v12-optimal-switching](https://github.com/lhaochen118-ship-it/ECG/tree/research/v12-optimal-switching) |
| V13.3 và mọi V14 | ECG_V13_Multi_Model_Generalization.zip | [research/v12-multi-model-generalization](https://github.com/lhaochen118-ship-it/ECG/tree/research/v12-multi-model-generalization) và sources.json trong ZIP V13 |

SHA-256 đã kiểm tra cho hai bản ZIP có sẵn lúc bàn giao.

~~~text
ec0ac6af1c67844283893d41e6463a24704d6494c1a0920a885608d07e4ed925  ECG_V12_Optimal_Switching_Policy.zip
de7b7ee161444d3a8dffe9dd8924a3f415f2c3cfb766cc39431e96dad7ee0a42  ECG_V13_Multi_Model_Generalization.zip
~~~

Trong bản giải nén sạch, đọc README và kiểm tra manifest trước khi chạy. V13.3 dùng Python 3.12, cài requirements.txt rồi chạy bash replay.sh quick. Mặc định tận dụng dự đoán và bảng đã có, chỉ tái chạy một ô để kiểm chứng. Giữ thư mục gốc bất biến. Nếu thiếu ZIP, vẫn làm được định lý, phản ví dụ và thử nghiệm tổng hợp. Ghi rõ tệp cần thiết trước khi chuyển sang benchmark. Không bịa kết quả. Nếu cần xuất lại PDF bằng LaTeX, lấy tệp kiểu từ paper/ trong ZIP V13.

## 5. Prompt sao chép cho chat mới

> Hãy mở repo https://github.com/lhaochen118-ship-it/ECG trên nhánh V14, đọc START_HERE.md, PROTOCOL.md và hồ sơ V14.2 Effective Model Complexity. Tiếp tục riêng V14.2 từ P0. Đọc lại V13.3 và tìm ECG_V13_Multi_Model_Generalization.zip trong thư viện tệp cùng tài khoản. Chạy check_examples.py. Tự kiểm tra chứng minh E1, E2 và phản ví dụ stable rank. Viết kiểm thử độc lập trên lô nhỏ, sau đó triển khai P1 nếu đủ điều kiện. Giữ các đối chứng Full, Grid, MeanMax, AnchorMax và cùng đường lấy nhãn khi so tác động nén. Tận dụng bảng cũ, không chạy lại benchmark đã có nếu không cần. Tách kết quả tổng hợp, phát triển và xác nhận mới. Lưu code, cấu hình, seed, log, số liệu và next.md trong thư mục riêng của V14.2. Nếu kết quả giảm nhẹ hãy rà code và thử biến thể có lý do trước khi kết luận. Không thay tiêu chí sau khi xem kết quả. Báo cáo ngắn bằng tiếng Việt và dẫn đường tới tệp chi tiết.

Muốn đổi hướng, thay mã, tên hướng, gói ZIP và phần nhiệm vụ sau câu đầu bằng đoạn **Lệnh giao việc cho chat mới** cuối hồ sơ tương ứng. Không ghép các hướng vào cùng thư mục nếu chưa tách đóng góp từng hướng.

## 6. Đóng một lượt nghiên cứu

Ghi rõ trên next.md điều đã chạy, cấu hình, tệp mới, giả thuyết còn mở, thiết lập lỗi và giả thuyết đã bị bác bỏ. Nêu đồng thời số bộ thắng, hòa, thua, chênh U, CI theo bộ, Bad và Harm. Ghi bước tiếp theo đủ nhỏ để chạy ngay. Không suy diễn xác suất được nhận ở hội nghị từ số bộ thắng. Chưa có benchmark V14 trong lần bàn giao này.
