# negative_findings/ — Kết quả âm / null

Giả thuyết bị bác, không có hiệu ứng, thua baseline, novelty bị chiếm, null result. Kết quả âm cũng là kết quả: ghi đầy đủ để không chạy lại và để viết phần limitations. Thư mục anh em: [`../positive_findings/`](../positive_findings/README.md) (kết quả hỗn hợp được tách làm hai, cùng ID ở cả hai nơi).

## File theo dòng nghiên cứu
| File | Dòng nghiên cứu | Nguồn chi tiết (bằng chứng đầy đủ) |
|---|---|---|
| [`tier_quant_V10_V14.md`](tier_quant_V10_V14.md) | dòng qlab V10–V14: PTQ LLM phân bổ bit theo tier, kernel, 70B (GPU) | `experiments/qlab_docs/HANDOFF.md, RESULTS_V10–V14` |
| [`tier_quant_V15.md`](tier_quant_V15.md) | dòng qlab V15–V16: kiểm định đa mô hình, ước lượng Fisher bền vững (seqnorm) — V15-N1…N6; V16-N1…N5 (cùng file V15) | `experiments/qlab_docs/REPORT_V15_V16.md, RESULTS_V15/V16` |
| [`V9_handoff_phase1-5.md`](V9_handoff_phase1-5.md) | handoff V9.0, Bước 1–5: pilot, CPU diagnostics, gate | `handoff/Quantization_AI_Full_Handoff_Phases_1-5_V9.0/…/outputs/step_05/` |
| [`egc_v2.md`](egc_v2.md) | dòng ECG: EGC v2.0 (Evidence-Gated Consolidation) — J1.1–J3.7, gate G0–G3 | `docs/HANDOFF.md`, `results/*/status.json`, `state/DECISIONS.md` |
| [`ecg_v3_v4_v5.md`](ecg_v3_v4_v5.md) | dòng ECG V3–V5.1 (CRB, CSRA) | `research_v3..v5/STATUS_V*.md`, `research_v5/HANDOFF_V5.md` |
| [`ecg_v6.md`](ecg_v6.md) | dòng ECG V6.0 SABER | `research_v6/STATUS_V6.md`, `research_v6/HANDOFF_V6.md` |
| [`ecg_v7.md`](ecg_v7.md) | dòng ECG V7 SABER-X + CMM, X5 biến thể, X6 xác nhận mới — V7-P1…P7, V7-N1…N11 | `research_v7/STATUS_V7.md`, `research_v7/FINAL_REPORT_V7.md`, `research_v7/RECLASSIFICATION_V7.md` |

Các file ở đây là **bản rút gọn có trỏ nguồn**; số liệu đầy đủ, bảng và log vẫn nằm ở nguồn. Khi số ở đây khác nguồn, nguồn đúng — sửa lại mục ở đây.

## Cách thêm mục mới (bắt buộc khi có kết quả mới)
Dòng nghiên cứu mới → tạo file mới cùng tên ở cả hai thư mục và thêm vào bảng trên.
```
### <ID giả thuyết hoặc NEW-yyyymmdd-n> — <phát biểu một câu, có hướng>
- **Bằng chứng:** model/dữ liệu/cấu hình, số liệu chính (CI), số seed
- **Độ tin cậy:** cao/trung bình/thấp (+ lý do)
- **Hàm ý:** làm gì tiếp / dùng ở đâu
- **Nguồn:** `<đường dẫn>` §
```
- ECG VECTOR (2026-12-16/17): `ecg_vector.md`
