# CLAUDE.md — ECG (EGC v2.0: Evidence-Gated Consolidation)

Đọc theo thứ tự, chỉ mở đúng phần cần (T1):
0. **Mục lục toàn phiên V3→VECTOR (nhánh `V8`): `docs/SESSION_INDEX_V8.md`.** VECTOR (2026-12-16, sau V7): `research_v7/vector/STATUS_VECTOR.md` + `HANDOFF_VECTOR.md` (W0 6/6, W1 28/28, W2 GATE PASS 20/21, W3 GATE FAIL: primary 0 deploy trên real — chẩn đoán `results/w3_diag/DIAG.md`; W4 chưa chạy — cần ≥12 family mới).**
   Trước đó (2026-12-16): `research_v7/HANDOFF_V7.md` + `research_v7/STATUS_V7.md` (SABER-X + CMM, 5/5 gate PASS; sau D-033: X5 biến thể + X6 xác nhận mới, `research_v7/RECLASSIFICATION_V7.md`; tái lập `research_v7/REPRODUCE_V7.md`, paper `research_v7/PAPER_NOTES_V7.md`); trước đó `research_v6/HANDOFF_V6.md` + `research_v6/STATUS_V6.md` (SABER V6.0); trước đó `research_v5/HANDOFF_V5.md` + `research_v5/STATUS_V5.md`** (V3→V4→V5.1, toàn bộ kết quả, giả thuyết, hướng tiếp).
1. File này. 1b. `docs/HANDOFF.md` (chuyển giao đầy đủ: kết quả, giả thuyết, suy luận, việc tiếp) + `docs/DIRECTION_B_STRONGER_MEMORY.md` (hướng b). 2. `state/STATE.md` (3 việc tiếp theo + blocker). 3. `docs/IMPLEMENTATION_PLAN.md` (chia việc, luồng,
   slot). 4. `docs/OPS_PLAYBOOK.md` (bài học → cơ chế trong code). 5. Kế hoạch gốc: `docs/plan/` (RESEARCH_MASTER_PLAN,
   EXPERIMENT_REGISTRY.json, EXECUTION_PLAN.yaml, ALGORITHM_SPECIFICATION.md) — nguồn sự thật về khoa học.
6. Kinh nghiệm kế thừa: `knowledge/README.md` (tra theo ID bằng `grep -rn "<ID>" knowledge/`).

## Luật bất biến (không ngoại lệ)
- **Bảo mật.** Token Kaggle chỉ ở `$SCRATCH/secrets/accounts.tsv` (chmod 600, ngoài repo). Không ghi token/tên tài
  khoản thật vào repo, log commit, memory. Repo PUBLIC: mọi file commit chỉ có alias `e01/e02/e03`. Trước MỖI commit:
  `git grep -nE 'KGAT_[A-Za-z0-9]{6}'` và grep tên tài khoản thật (danh sách ở scratchpad) phải rỗng.
- **Không đụng kernel không phải của mình** (tiền tố `ecg-`); tài khoản dùng chung với dự án khác. Chỉ huỷ kernel
  `ecg-*` khi chắc chắn QUEUED.
- **GPU (chủ dự án 2026-12-13, D-021, thay quy tắc cũ "không L4"):** acc có L4 x4 (`research_v2/ops/gpu_caps.json`) →
  ưu tiên L4 x4, code phải dùng cả 4 GPU / 96 GB (`research_v2/lib/multigpu.py` + `bsfallback.py`), QUEUED > 20 phút →
  huỷ, đẩy lại; 3 lần không chạy → acc khác. Acc không có L4 x4 → RTX PRO 6000 (`machine_shape: NvidiaRtxPro6000`,
  `competition_sources: ["generalist-gaming-agent"]`), cùng quy tắc, giới hạn 40 phút. Trước khi đẩy: kiểm kỹ, không lỗi,
  không chỗ chưa tối ưu (krun precheck). Dùng `python research_v2/ops/krun.py`. `enable_internet: false`, tài sản offline
  qua dataset. T4 chỉ e01/e02.
- **Invariant I1–I6 của plan** (S/V tách trước mọi thứ; bộ nhớ/proposal không đọc y_V; tham chiếu = memory-only;
  clip H, M; Bonferroni α/|C|; mặc định chỉ đổi qua J1.4/J1.6/J2.2 và ghi `state/DECISIONS.md`).
- **Khoá giao thức bằng commit trước khi đọc kết quả**; kết quả âm báo như đã chạy; không chọn biến thể trên test.
- **Code tối ưu nhưng tương đương bit**: mọi tối ưu `ecl/` phải qua `tests/test_equivalence.py` (so với `ecl/_reference`).
- Đổi hướng nghiên cứu, mở PR, xoá dữ liệu, viết lại lịch sử git: hỏi chủ dự án.

## Vận hành (tóm tắt; chi tiết `docs/OPS_PLAYBOOK.md`)
- **Quy tắc giao tiếp & tự chủ (chủ dự án 2026-12-15, D-028; chi tiết `research_v6/OPS_RULES_V6.md`):** hạn chế in nội dung
  ra màn hình — chỉ hiện thanh tiến độ %; khi xong (hầu hết) mới báo kết quả tích cực/tiêu cực trên bao nhiêu test case.
  Không dừng lại hỏi ý kiến; hướng/ý tưởng mới tự nghĩ ra → ghi vào repo (`research_v6/NEXT_BATCH_IDEAS.md`) để lần
  sau chạy đồng loạt. Không cần phát cảnh báo về token Kaggle/HuggingFace (vẫn KHÔNG commit token). Chỉ hỏi khi gặp
  vấn đề môi trường hoặc cần thêm acc Kaggle để tăng tốc.
- **Thang đánh giá (chủ dự án 2026-12-16, D-033; `research_v7/OPS_RULES_V7.md`):** chỉ gắn FAIL cho một hướng khi kết quả
  thực sự rất tiêu cực; hướng FAIL → rà code kỹ (ghi biên bản); hướng hơi âm (MILD_NEG) → bắt buộc thử biến thể/setup khác.
- Điều phối: `python ops/kq.py loop ops/plan.json` (nền) ; trạng thái `python ops/kq.py status`; plan sinh bởi
  `python ops/make_plan.py`. State bền ở `$SCRATCH/kqwork/` (sống qua restart container), bản ẩn danh
  `ops/state_anon.json`.
- **Trạng thái 2026-12-12: dự án DỪNG (D-014), loop đã tắt — KHÔNG bật lại loop trừ khi chủ dự án yêu cầu; đọc `docs/HANDOFF.md`.**
- **research_v1 (gói ECG_Research_Handoff_V1.1, 12–13/12): Wave 0 PASS, Wave 1 xong, Wave 3 (D04-C, D10-C) CONFIRMED 13/12 — đọc `research_v1/HANDOFF_RV1.md` rồi `research_v1/STATE_RV1.md`.** Kaggle research_v1 dùng `research_v1/ops/kpush.py` (không dùng loop cũ).
- Khi đang chạy: mỗi lượt việc đầu tiên kiểm loop sống bằng `ps -eo pid,etime,cmd | grep "[k]q.py loop"` (`pgrep -f` tự khớp
  chính lệnh chờ, ECG-OPS-07); chết → bật lại (QL-A57). Không `sleep`
  trong turn; chờ bằng tiến trình nền hoặc `send_later` (QL-A60).
- Slot: 2 GPU + 5 CPU mỗi tài khoản, lấp đầy e01 trước; slot trống → đẩy ngay (≤ 30 s). Kernel của dự án khác trên
  cùng tài khoản được đếm (không đụng).
- Job < 10 phút trên 4 vCPU có thể chạy cục bộ (D-001); còn lại lên Kaggle CPU; GPU chỉ J2.0/J2.1/J2.8/J3.2 theo plan gốc (thực tế thêm J2.1c, J2.8x, J3.3, J3.4 trên RTX).
- Gate: `python ops/merge.py <job>` → `results/<job>/status.json`. Job phụ thuộc chạy ngay khi gate PASS (T10);
  job `spec` chạy trước gate, chỉ được nhận nếu gate PASS cùng defaults hash (D-003).

## Bản đồ code
- `ecl/` — ECL v1 + EGC v2 (tối ưu), `ecl/_reference/` bản gốc để kiểm tương đương (không sửa).
- `bench/` — synth (SYN-*), stats (CI, Holm, W/T/L), datasets (registry OpenML đóng băng + manifest sha256).
- `experiments/runner.py` — chạy unit (process pool, LPT động, ghi từng unit, resume, budget 11 h, OOM → giảm worker).
- `experiments/jobs/J*_*.py` — mỗi job: `units()`, `run(unit)`, `reduce(rows)`.
- `ops/` — kq.py (Kaggle), merge.py (gate), make_plan.py.
- `results/<job>/` — rows.jsonl + status.json (gate), `results/raw/` — dữ liệu từng shard/attempt.
