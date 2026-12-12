# IMPLEMENTATION PLAN — EGC v2.0 (code, chia việc, chia luồng, slot)

Nguồn khoa học: `docs/plan/` (registry 23 job J1.1–J3.7, gate G0…G3). File này chỉ nói **làm thế nào chạy nhanh nhất
mà không đổi khoa học**. Trạng thái sống: `state/STATE.md`; quyết định: `state/DECISIONS.md`.

## 1. Nguyên tắc tối ưu thời gian (đo trước, rồi mới lập lịch)
| Đo được (container 4 vCPU, code tối ưu) | Hệ quả |
|---|---|
| EGC fit n=500: 0.77 s, n=2000: 4.7 s (gốc 1.32 / 6.06 s; tương đương bit) | Toàn bộ Đợt 1 tổng hợp < 10 phút: chạy cục bộ (D-001) |
| J1.2 600 fit = 305 s; J1.3 23 s; J1.4 50 s; J1.6 ~60 s | Gate G0/G1a/G1b xong trong ~7 phút sau khi code xong |
| Phiên Kaggle: queue + boot vài phút; CPU queue trên tài khoản RTX có thể kẹt (QR-A01) | Kaggle chỉ cho job ≥ 10 phút hoặc cần GPU; probe trước khi đổ hàng loạt |
| Script kernel J1.5 (code + 6 bộ dữ liệu) = 481 KB < 900 KB | Không cần dataset cho Đợt 1–2 CPU; dataset tài sản chỉ cho GPU (wheel + trọng số TFM) và TabArena |

Ước lượng của registry (≈ 85 CPU-h + 65 GPU-h) là cho code chưa tối ưu; số đo thật thấp hơn nhiều cho phần CPU.
Đường găng thật là **GPU (TFM)**: J1.5 → J2.0 (G1d) → J2.1 (G2, ~40 GPU-h) → J3.2 → J3.3 → J3.7.

## 2. Chia việc (module, trạng thái)
| Việc | File | Trạng thái |
|---|---|---|
| ECL/EGC tối ưu, kiểm tương đương bit | `ecl/`, `tests/test_equivalence.py` | XONG |
| Runner unit (process pool, LPT động, resume, budget, OOM) | `experiments/runner.py` | XONG |
| SYN-* + thống kê | `bench/synth.py`, `bench/stats.py` | XONG |
| Registry dữ liệu thật (OpenML id + md5 + sha256 đóng băng) | `bench/datasets.py`, `bench/datasets_manifest.json` | J1.5 XONG; J2.4/J2.6/TabArena: làm tiếp |
| Đợt 1: J1.1–J1.7 | `experiments/jobs/J1_*.py` | XONG, đã chạy (G0, G1a PASS; G1b FAIL) |
| Đợt 2 CPU tổng hợp: J2.3, J2.7; Đợt 3: J3.1, J3.5 (J3.6 huỷ theo G1b) | `experiments/jobs/J2_3.py` … | đang viết |
| J2.2 ablation, J2.4 shift, J2.6 phân loại | `experiments/jobs/` | làm sau J1.5 |
| Bộ nhớ TFM (TabPFN-2.5 / TabICL-v2) + Δ tổng quát (2 lần gọi in-context, batch nhiều cột nhãn) | `ecl/memory_tfm.py`, `ecl/egc.py` | thiết kế §4 |
| Tài sản offline cho RTX (wheel tabpfn/tabicl + checkpoint) | dataset Kaggle public | làm cùng TFM |
| Điều phối Kaggle + gate | `ops/kq.py`, `ops/merge.py`, `ops/make_plan.py`, `tests/test_kq.py` | XONG (mock test 4/4) |
| Invariant tests §19.4 | `tests/test_invariants.py` | làm tiếp |
| Gói tái lập J3.3, kiểm toán J3.7 | — | Đợt 3 |

## 3. Chia luồng và slot
- **Tài khoản:** e01, e02 (chính), e03 (dự phòng) — mỗi cái 2 GPU + 5 CPU, nhưng **dùng chung với dự án khác**:
  `kq.py sync` đếm kernel của họ (lúc 16:05 UTC e01 đã có 4 CPU + 1 GPU của dự án khác).
- **Thứ tự lấp:** e01 → e02 → e03 (T7). Slot trống → đẩy ngay trong ≤ 30 s (một vòng `cycle`).
- **Probe trước** (QR-A01): J0.GPU (RTX) trên e01, J0.CPU trên e02/e03. Tài khoản có CPU QUEUED > 25 phút → `cpu_bad`.
- **Trong phiên:** processes, không BLAS threads (OMP=1, workers = vCPU), hàng đợi động LPT; ghi từng unit; ngân
  sách 11 h; heartbeat 300 s; meta.json ghi cuối.
- **Shard:** `n_shards = ceil(CPU-h / 1.5)` để mỗi phiên CPU xong ~25 phút: nhiều phiên ngắn lấp slot nhanh, lỗi mất ít.
- **GPU (J2.1):** một phiên RTX = một nhóm (dataset × n-regime), TFM nạp 1 lần/phiên, nhiều split trong phiên;
  batch nhiều cột nhãn trong một forward (§4).

## 4. Bộ nhớ TFM (J2.0) — thiết kế để GPU không lãng phí
- Spec (§15.2–15.3): F(x; X_ctx, r) = TFM(x | {(x_j, r_j)}); Δ tổng quát = ηh(x) + F(x; r − ηh_ctx) − F(x; r)
  ("hai lần gọi in-context").
- **F(x; r) dùng chung** cho mọi ứng viên trong một bước/fold: 1 lần gọi. Mỗi ứng viên thêm 1 cột nhãn r − h_ctx.
- **Batch theo cột nhãn**: mọi ứng viên của một bước/fold đi chung một forward (cùng X_ctx, X_q; khác nhãn).
- Line search η: dùng Δ₁ (η = 1) và giả định tuyến tính trong η chỉ để *xếp hạng/chọn η trên S*; trên V,
  Δ của bước đã chọn được tính đúng bằng 2 lần gọi tại η đã chọn → chứng nhận đúng spec, tính hợp lệ không đổi
  (proposal chỉ dùng S). Ghi thành quyết định khi cài.
- Tài sản: wheel + checkpoint trong dataset Kaggle public, RTX không internet (QR-A03).

## 5. Quy trình mỗi đợt
1. Viết job → `ast.parse` + unit test + smoke 4 unit cục bộ (T3). 2. Commit (khoá giao thức). 3. `make_plan` →
`kq.py loop` (nền). 4. Hẹn `send_later` theo thời gian job thật (T8). 5. Shard xong → `merge` → gate → đẩy job kế (T10).
6. Ghi DECISIONS/ISSUES, cập nhật `state/STATE.md`, commit kết quả (ẩn danh).
