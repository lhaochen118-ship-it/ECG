
# TÓM TẮT TIẾNG VIỆT — ECG RESEARCH MASTER PLAN V1.0

## 1. Kết luận chính

Không nên tiếp tục xem EGC v2.0 là hướng mặc định để tạo ra một tabular learner vượt trội nói chung. Ý tưởng kết hợp memory + structural learner + statistical certification vẫn đáng giữ lại như một baseline nghiên cứu, nhưng bằng chứng hiện tại chưa chứng minh được tính cạnh tranh với các tabular foundation model mạnh.

Khuyến nghị: giữ nguyên EGC v2.0 và toàn bộ negative results làm tài sản nghiên cứu; không tiếp tục tuning RBF như chiến lược trung tâm. Thay vào đó, mở 12 hướng nghiên cứu độc lập và để bằng chứng thực nghiệm quyết định hướng nào được đầu tư sâu.

## 2. Những vấn đề quan trọng đã phát hiện

1. **Memory quá yếu:** KernelMemory sử dụng RBF đẳng hướng trên dữ liệu đã chuẩn hóa. Cách biểu diễn này không đủ linh hoạt với dữ liệu hỗn hợp, missingness, high-cardinality, local anisotropy và cấu trúc tương tác phức tạp.
2. **Candidate library quá hẹp:** Default gồm CONST/LIN/SHAPE/PAIR. Nó có thể bỏ lỡ XOR, pure interaction, higher-order interaction và các cơ chế latent đã bị xoay khỏi trục feature.
3. **Complementarity chưa được chứng minh:** J2.1c có 121/123 unit không có bước chứng nhận. Điều này chỉ cho thấy candidate hiện tại hiếm khi tìm được cải thiện an toàn trong protocol đã thử; không chứng minh mọi TFM residual đều không thể học.
4. **Kiểm định thống kê có vấn đề:** duplicate rows có thể lọt qua cả S và V, vi phạm giả định IID. Bootstrap trên số ô rất nhỏ và phụ thuộc cũng không đáng tin.
5. **Benchmark đã cũ:** So sánh trước đây chủ yếu dựa trên TabICLv2. Cần thêm TabPFN-3.5, Kumo Tabular, và chỉ benchmark LimiX-2 trong phạm vi license cho phép.
6. **Metric chưa khớp:** EGC chứng nhận Huber risk nhưng thường báo cáo RMSE. Bảo đảm cho Huber không tự động là bảo đảm cho RMSE.
7. **Reproducibility:** J3.3 phát hiện version gaps và comparator bugs; cần lock code, môi trường, checkpoint, dataset và split hashes.

## 3. Diễn giải đúng kết quả cũ

- J3.7 “0/7” nghĩa là các publication-level claims chưa được thiết lập, không phải bảy giả thuyết độc lập đều bị bác bỏ.
- J3.1 duplicates vi phạm giả định IID; không được coi là phản ví dụ hợp lệ cho định lý IID.
- J3.4 26/26 MEM-KERNEL là chẩn đoán mạnh, không phải chứng minh nhân quả rằng chỉ cần thay memory là giải quyết hết vấn đề.
- J2.1c 121/123 zero-step là bằng chứng cho giới hạn của candidate library hiện tại, không phải bằng chứng không tồn tại residual structure.
- Refit trên S∪V không được thừa hưởng bảo đảm của predictor đã chứng nhận trên S/V.

## 4. Mười hai hướng nghiên cứu độc lập

| ID | Hướng | Cơ chế cốt lõi |
|---|---|---|
| D01 | Model-native TFM adaptation | Parameter-efficient adaptation của attention/query-key |
| D02 | Query-conditioned context retrieval | Retrieval có diversity, label và group coverage |
| D03 | Typed multi-scale memory geometry | Geometry phù hợp mixed-type, missingness và local scale |
| D04 | Latent low-dimensional mechanism discovery | Sparse multi-index, projection pursuit, rotated interactions |
| D05 | Cross-environment invariant learning | Học cơ chế ổn định qua các environment |
| D06 | Shift-aware online adaptation | Phát hiện drift, cập nhật online và risk calibration |
| D07 | Specialist router | Kết hợp TFM, GBDT, MLP, local và structural experts |
| D08 | Symbolic/programmatic discovery | Khám phá phương trình với complexity control |
| D09 | Predictive memory compression | Nén context/coreset nhưng giữ chất lượng dự đoán |
| D10 | Cluster-aware anytime certification | Kiểm định đúng ở cấp group/cluster |
| D11 | Reversible continual learning | Cập nhật có thể rollback khi drift |
| D12 | Meta-learned algorithm selection | Chọn model theo metadata và OOF behavior |

Các hướng này không phụ thuộc tuyến tính vào nhau. D04 thất bại không được phép chặn D05; D01 thất bại không được phép chặn D10.

## 5. Ưu tiên ban đầu

- **Tier 1:** D04, D05, D10, D01.
- **Tier 2:** D02, D07, D06, D03.
- **Tier 3:** D08, D09, D11, D12.

Đây chỉ là thứ tự ưu tiên để phân bổ nguồn lực, không phải kết luận rằng các hướng Tier 2/3 không có giá trị.

## 6. Kế hoạch thực hiện

**Wave 0 — Integrity & baseline refresh**
- Tái lập code và môi trường.
- Sửa thống kê, group split và duplicate handling.
- Bổ sung TabPFN-3.5, Kumo, TabICLv2 và baseline mạnh.
- Tạo bộ dữ liệu xác nhận hoàn toàn mới.

**Wave 1 — Independent screening**
- Chạy D01-S đến D12-S song song sau khi Wave 0 pass.
- Mỗi hướng dùng 3 seed cho screening, parameter grid thưa, một câu hỏi khoa học chính.

**Wave 2 — Direction-specific development**
- Chỉ phát triển sâu hướng vượt gate của chính nó.
- Khi D04 pass, có thể chạy D04-D ngay, không cần chờ D05/D06.

**Wave 3 — Fresh confirmation**
- Chỉ 2–4 hướng mạnh nhất được xác nhận trên dữ liệu chưa từng dùng để lựa chọn phương pháp.
- Khóa code, config, checkpoint, dataset và split trước khi chạy.

## 7. Trạng thái thực thi hiện tại

Đây là bộ tài liệu nghiên cứu và kế hoạch chuyển giao, không phải báo cáo đã chạy các thí nghiệm mới.

- Không restart Kaggle orchestration loop.
- Không sửa source code hoặc commit lên GitHub.
- Không thay đổi branch hoặc xóa kết quả cũ.
- Cần chủ dự án phê duyệt trước khi Agent triển khai code hoặc khởi động lại orchestration.

## 8. Nguyên tắc quan trọng nhất

Không bảo vệ EGC chỉ vì đã đầu tư nhiều công sức. Không biến nghiên cứu thành việc spam hyperparameter. Không tuyên bố SOTA hoặc novelty khi chưa có prior-art audit và fresh confirmation. Mỗi hướng phải có giả thuyết, cơ chế, phép thử có thể bác bỏ và tiêu chí pass/fail được đăng ký trước.
