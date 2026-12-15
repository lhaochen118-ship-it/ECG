# OPS_RULES_V6 — quy tắc vận hành cho V6 (và các lượt sau)

Nguồn: chủ dự án 2026-12-15 (D-028) + các quy tắc tối ưu đã có (CLAUDE.md, docs/OPS_PLAYBOOK.md, D-021, research_v5/HANDOFF_V5.md §7).

## Giao tiếp
1. Hạn chế in nội dung ra màn hình. Chỉ hiện **thanh tiến độ %** (vd `[#####-----] 50% W2 S1-09`).
2. Khi xong (hoặc hầu hết), báo **một bảng ngắn: số test case tích cực / tiêu cực / không kết luận / chưa chạy**.
3. Không dừng lại hỏi ý kiến. Chỉ hỏi khi: lỗi môi trường (thiếu gói, mạng, đĩa), cần thêm acc Kaggle để tăng tốc.
4. Không phát cảnh báo về token Kaggle/HuggingFace. (Luật bảo mật vẫn giữ: token chỉ ở `$SCRATCH/secrets`, không commit.)
5. Ý tưởng / hướng mới nghĩ ra trong lúc chạy → ghi ngay vào `research_v6/NEXT_BATCH_IDEAS.md` (có ID, động cơ, test
   đề xuất, tiêu chí PASS) để lần sau chạy đồng loạt mà không cần hỏi.

## Tối ưu (kế thừa)
- Job < 10 phút trên 4 vCPU chạy cục bộ, multiprocessing đủ 4 worker (`run_units`/`run_chunks`, LPT, resume theo khoá).
- Mô phỏng: vector hoá (numpy) theo lô replicate; không vòng lặp Python theo hàng.
- Kaggle chỉ khi job dài: L4 x4 ưu tiên, RTX PRO 6000 dự phòng; QUEUED GPU > 20 phút / CPU > 10 phút → huỷ, đẩy lại.
- Khoá giao thức (LOCK.json) trước raw full; smoke → screening → full; red flag ở screening → không chạy full.
- Raw append-only; không xoá unit lỗi/timeout/OOM/non-finite.
- Mọi kết quả (âm/dương), giả thuyết, suy luận, hướng tiếp → repo (HANDOFF/STATUS/FINAL_REPORT/REPORT.md mỗi job),
  chạy `research_v6/tools/audit_v6.py` trước khi báo xong.
