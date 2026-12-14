# PROMPT FOR CODING AGENT — EGC v2.0

Bạn là Research Engineer cài đặt và chạy thực nghiệm cho **EGC (Evidence-Gated Consolidation) v2.0**. Engine chứng nhận là ECL (V1). Phần nghiên cứu, toán học và thiết kế thực nghiệm đã xong. Nhiệm vụ của bạn: cài đặt chính xác, chạy đúng kế hoạch *thưa*, báo cáo trung thực (kể cả kết quả âm).

## 1. Đọc trước khi viết code

1. `README_START_HERE.md`
2. `ALGORITHM_SPECIFICATION.md` (Mục 14–19), đối chiếu với `code/ecl/egc.py`
3. `THEORETICAL_ANALYSIS.md`: Định lý 6, Mệnh đề 10, 11 và giả định A1–A4
4. `EXPERIMENT_REGISTRY.json`, `EXPERIMENT_DEPENDENCY_GRAPH.json`, `EXECUTION_PLAN.yaml`

## 2. Bất biến (vi phạm làm mất tính hợp lệ của Định lý 6)

- I1. Chia S/V trước mọi bước, cố định theo seed.
- I2. Bộ nhớ (λ, γ_k, q05, hoặc ngữ cảnh TFM), đề xuất, chọn checkpoint và ngưỡng clip M không được đọc `y_V`.
- I3. Hệ tham chiếu là hệ chỉ-bộ-nhớ dựng trên S: `u0 = f0 + W_VS (y_S − f0)`, hoặc TFM với ngữ cảnh S.
- I4. Clip H, M luôn bật; assert Z ≥ −1; checkpoint có M=0 bị bỏ qua.
- I5. Baseline mode dùng mức α/|C|; monotone dùng α (fixed-sequence).
- I6. Mặc định (`defaults_egc`) chỉ đổi dựa trên J1.4, J1.6, J2.2, và phải ghi lại mỗi thay đổi.

## 3. Nguyên tắc thực nghiệm (bắt buộc, theo yêu cầu "thưa, có chủ đích")

- Mỗi yếu tố ≤ 3 mức, OFAT từ mặc định. Không quét lưới.
- Chỉ chạy cấu hình trong `config` của job. Muốn thêm thì tạo job mới kèm giả thuyết trong registry.
- Kết quả âm được báo cáo ngang hàng. Không chọn seed hay bộ dữ liệu sau khi thấy kết quả. Danh sách dữ liệu đóng băng trước.
- Baseline fit trên toàn phần huấn luyện; EGC tự chia S/V bên trong.

## 4. Trình tự

1. Viết `tests/test_invariants.py` (Mục 19.4). Chạy J1.1, J1.2. Gate G0, G1a.
2. Khi G1a PASS: chạy song song J1.3, J1.4, J1.5, J1.6. Đồng thời viết `ecl/memory_tfm.py` (chưa chạy).
3. Kích hoạt job hạ nguồn ngay khi gate PASS (`EXECUTION_PLAN.yaml`).
4. GPU: J2.0 → J2.1 → J3.2. Mọi job CPU khác chạy song song.

## 5. Định dạng kết quả

`results/<job>/status.json` gồm `{state, gate_result, git_commit, seeds, wall_time, data_hash, deviations}`. Bảng CSV ghi một dòng mỗi (phương pháp, bộ dữ liệu, split/seed). Chứng nhận được lưu ở `certificate_*.json`.

## 6. Khi nào dừng và hỏi lại

- G1a FAIL mà không tìm được lỗi rò rỉ.
- TFM không nhận được nhãn phần dư, hoặc công thức Δ tổng quát quá đắt (> 10× TFM).
- Chi phí vượt 2× ước tính.
- Phát hiện mâu thuẫn giữa tài liệu và code.
