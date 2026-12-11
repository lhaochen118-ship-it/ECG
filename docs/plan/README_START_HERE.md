# README — START HERE

**Dự án:** Machine Learning Research Master Plan **V2.0** (lần thực hiện thứ hai của Master Prompt, với khảo sát mở rộng).
**Thuật toán:** EGC (Evidence-Gated Consolidation) v2.0. Engine chứng nhận là ECL (V1).
**Repository nghiên cứu:** `https://github.com/lhaochen118-ship-it/ml`. Trạng thái ban đầu: `main@623241ff`, gần như trống.
**Ngày lập:** 11/12/2026.

## EGC là gì? (5 dòng)

EGC học bằng hai hệ bổ trợ, lấy cảm hứng từ lý thuyết hệ học bổ trợ của não (Go-CLS):

- **Hệ nhanh F** là một bộ nhớ in-context hoặc phi tham số (kernel ridge trong prototype; TabPFN/TabICL trong kế hoạch). Nó ghi nhớ phần dư.
- **Hệ chậm G** là các khối cấu trúc tường minh (tuyến tính, hình dạng đơn biến, tương tác cặp, chương trình do LLM đề xuất).
- **Cổng bằng chứng:** một quy luật chỉ được chuyển từ F sang G khi một e-process anytime-valid trên dữ liệu chưa dùng chứng nhận rằng *hệ kép* tốt hơn. Đại lượng được đo là $\Delta=h-Wh$, tức phần bộ nhớ chưa biểu diễn được.
- **Bảo đảm:** với xác suất ≥ 1−α, EGC không tệ hơn hệ chỉ-bộ-nhớ (ví dụ chính TFM). Ngoài vùng dữ liệu, chỉ tri thức đã chứng nhận được dùng.

## Nội dung bộ tài liệu

| Tệp | Vai trò |
|:--|:--|
| `Machine_Learning_Research_Master_Plan_V2.0.pdf` | Tài liệu đầy đủ (31 mục + 2 phụ lục) |
| `RESEARCH_MASTER_PLAN.md` | Cùng nội dung, dạng Markdown |
| `ALGORITHM_SPECIFICATION.md` | Mục 14, 15, 17, 18, 19: đủ để cài đặt |
| `THEORETICAL_ANALYSIS.md` | Mục 16: Định lý 1–6, Hệ quả 1–2, Mệnh đề 4–12, Conjecture 1–4 |
| `RESEARCH_IDEAS.md` | 50 ý tưởng (hướng A–E), đủ 12 trường |
| `HYPOTHESES.md` | 24 giả thuyết, tiêu chí ủng hộ/bác bỏ đặt trước, trạng thái sơ bộ |
| `EXPERIMENT_REGISTRY.json` | 23 job, cấu hình thưa (≤ 3 mức/yếu tố) |
| `EXPERIMENT_DEPENDENCY_GRAPH.json` / `.png` | Đồ thị phụ thuộc, 7 gate, đường găng, làn song song |
| `EXECUTION_PLAN.yaml` | Quy tắc thực thi, `defaults_egc`, đợt, làn, gate |
| `PROMPT_FOR_CODING_AGENT.md` | Prompt giao cho Coding Agent |
| `code/` | `ecl/` (V1 + `egc.py`), test, script thí nghiệm sơ bộ và kết quả |

Mọi ID (I01–I50, H01–H24, J1.1–J3.7, D01–D32, G0–G3, R01–R110) sinh từ cùng nguồn nên nhất quán giữa các tệp.

## Chạy nhanh

```bash
cd code
pip install -r requirements.txt                      # Python ≥ 3.10, scikit-learn ≥ 1.3
python -m pytest -q tests/                           # test_evalue (V1) + test_egc (V2)
python experiments/egc_selective.py                  # E1–E3 thưa, ~5 phút trên 2 lõi
```

```python
from ecl import EGC
m = EGC(alpha=0.05).fit(X, y)                        # hồi quy; mặc định beta=0.5, familiarity=True
m.predict(X_test)                                    # hệ kép có chứng nhận (fit trên S)
m.predict(X_test, memory=False)                      # "lesion": chỉ tri thức đã hợp nhất G
[s["spec"].name() for s in m.steps_]                 # các khối đã được chứng nhận
m.refit(X, y); m.predict(X_test, refit=True)         # refit trên S∪V (không có bảo đảm)
```

## Thứ tự đọc

1. Mục 1 (Executive Summary, bảng Δ V1→V2), Mục 5 (P1–P3), Mục 13.
2. Mục 14–17.
3. Mục 21–25 và Phụ lục B (kết quả sơ bộ, gồm cả kết quả âm).
4. `PROMPT_FOR_CODING_AGENT.md` nếu bạn là Coding Agent.

## Mức độ chắc chắn

Các nhãn: [ĐÃ KIỂM CHỨNG], [ĐỊNH LÝ], [PHÁC THẢO], [CONJECTURE], [GIẢ THUYẾT], [SƠ BỘ]. Mọi số liệu hiện có là **[SƠ BỘ]**: dữ liệu tổng hợp, 3 seed, chưa có dữ liệu thật, chưa tích hợp TFM.
