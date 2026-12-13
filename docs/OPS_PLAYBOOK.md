# OPS PLAYBOOK — bài học kế thừa → cơ chế trong ECG

Mỗi dòng: ID bài học (tra `grep -rn ID knowledge/`) → cơ chế đã cài (file) → cách kiểm.

## Kaggle, slot, tài khoản (`ops/kq.py`)
| Bài học | Cơ chế | Kiểm |
|---|---|---|
| T6/T7: 2 GPU + 5 CPU mỗi tài khoản, lấp đầy tài khoản đầu trước | `pick()` theo thứ tự file tài khoản, `MAXG=2`, `MAXC=5` | `tests/test_kq.py::test_fill_first…` |
| T10, quy tắc lần 4 mục 5: slot trống → đẩy ngay | vòng `cycle` 30 s: poll → merge gate → push | events.log `PUSH` ngay sau `DONE` |
| QL-A59: đếm slot lệch Kaggle, tài khoản dùng chung | `sync()` lúc khởi động + mỗi 20 phút: đếm kernel RUNNING/QUEUED của dự án khác (không đụng) | `SYNC eNN foreign_active=…` |
| QL-A59: "Maximum batch … session count" | tài khoản nghỉ 300 s, ép sync lại, không tính lần thử | — |
| QL-A17…A20: RTX cần `NvidiaRtxPro6000` + grant `generalist-gaming-agent`, internet tắt | `build()` metadata; test kiểm | `test_fill_first_rtx_meta…` |
| QL-A51: RTX nhận máy CPU (NO_GPU), image `kaggle-images/python` | guard GPU đầu kernel (`ECG_NO_GPU`, exit 3); 2 lần/tài khoản → `TIER-COOL` 2 h; `kq.py pullmeta <job>` xem image | `pullmeta` phải ra `kaggle-private-byod` |
| Quy tắc RTX 35 phút (nay 60 phút theo chủ dự án 2026-12-12; T4 60, CPU 25) / 5 lần → đổi tài khoản | `poll()` → `cancel_queued()` chỉ khi chắc QUEUED; `avoid` theo job | `test_queued_timeout…`, `test_running_is_never_cancelled` |
| QR-A01: CPU kẹt QUEUED trên tài khoản RTX | probe `J0.CPU` mỗi tài khoản; CPU QUEUED > 25 phút → `cpu_bad` + đổi tài khoản | `make_plan.py` probes |
| QL-A49/QL-B10: rate limit | cổng 1.6 s toàn tiến trình, 429 → nghỉ 90 s; UNKNOWN không bao giờ huỷ | — |
| QL-A20/A27: không đẩy lại lỗi xác định | CODE (Traceback/ECG_JOB_FAILED) và OOM → `NEEDS_FIX`; chỉ INFRA mới đẩy lại, 3 INFRA → NEEDS_FIX | `test_code_failure_is_not_repushed` |
| QR-A02: tải output cần `www.kaggleusercontent.com` | download kiểm `out/meta.json` + `rows.jsonl`; thiếu → INFRA | — |
| QL-A33: script < 1 MiB | assert < 900 KB khi build (J1.5 = 481 KB) | `build()` |
| QR-A03: RTX không internet | dataset public `ecg-assets` (wheel + checkpoint TabICL); không có trọng số TabPFN-2.5 (giấy phép) | probe J0.GPU in phiên bản gói |
| QL-A31/A55: repo public | alias e01…; `anon_text` cho state, log, kết quả tải về; grep trước commit | `test_fill_first…` kiểm anon |
| QL-A57: container thu hồi giết orchestrator | state JSON nguyên tử trong scratchpad (sống qua restart), khoá `fcntl` một instance, `send_later` đánh thức; đầu mỗi lượt kiểm loop bằng `ps -eo pid,etime,cmd | grep "[k]q.py loop"` (`pgrep -f` tự khớp chính nó, ECG-OPS-07); dự án dừng từ D-014 — không tự bật lại | — |
| QL-A60: không `sleep` trong turn | chờ bằng tiến trình nền / `send_later` | — |
| QL-A61: thêm job khi orchestrator chạy bản cũ | `code_sha` (git) gắn vào mỗi lần đẩy và mỗi dòng kết quả; đổi code → commit → khởi động lại loop | — |

## Trong phiên (`experiments/runner.py`)
| Bài học | Cơ chế |
|---|---|
| HMM-OPS-61, HMMREF-R20: processes, không BLAS threads | OMP/MKL/OPENBLAS=1 trước import; workers = vCPU (job GPU/TFM-CPU: workers=1, torch dùng mọi vCPU) |
| HMM-OPS-44/49: hàng đợi động LPT | `lpt_shards` (chia shard) + submit động theo est_s giảm dần |
| HMM-OPS-52/54: ghi từng unit, resume | `rows.jsonl` append từng unit; đẩy lại shard dở → rows cũ đi theo bundle, unit xong bị bỏ qua |
| HMM-OPS-10: trần 12 h | `budget_h=11`, không nhận unit mới nếu elapsed + 1.5×est vượt |
| HMM-OPS-62: OOM | worker `oom_score_adj=1000`; BrokenProcessPool → chạy lại phần còn lại với nửa số worker |
| HMM-OPS-63: treo không thấy | heartbeat 300 s kèm RSS |
| HMM-OPS-12/84: kết quả nửa chừng | `meta.json` ghi cuối (tmp + rename); merge chỉ nhận nguồn có meta, failed=0, remaining=[] |
| HMM-OPS-68: nuốt lỗi | lỗi unit in `ECG_UNIT_ERROR` + traceback, rc=2, `ECG_JOB_FAILED` |

## Phương pháp (`hmm_experience/02_…`)
| Bài học | Cơ chế |
|---|---|
| Khoá giao thức bằng commit trước khi đọc kết quả | commit df301ed trước khi merge Đợt 1; `code_sha` trong mọi dòng |
| Dữ liệu đóng băng | `bench/datasets_manifest.json` (OpenML id, md5 ARFF, sha256 npz) trước khi chạy J1.5 |
| Kết quả âm báo như đã chạy | G1b FAIL ghi D-006, không phân tích lại |
| Mặc định chỉ đổi qua job được chỉ định | D-004 (J1.4), D-005 (J1.6), defaults_hash trong dòng kết quả |
| Tương đương khi tối ưu | `tests/test_equivalence.py` (bit), `ecl/memory_tfm.py` batched = estimator gốc (≤ 1e-5) — test này (`tests/test_memory_tfm.py`) CHƯA TỒN TẠI, chỉ có smoke prototype 4.2e-6; cần viết |

## research_v1 (12–13/12/2026)
Bài học Kaggle/cục bộ mới (RTX internet OFF, bug bundle đường dẫn tương đối, watcher 2 h, đua job giữa 2 tài khoản, lỗi từng unit không được làm sập pool, không giết tiến trình chính khi worker còn chạy, EGC không tái lập giữa máy): `research_v1/HANDOFF_RV1.md` §3–4.
