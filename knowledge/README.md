# knowledge/ — kinh nghiệm kế thừa từ Quantization-AI- (bản sao nguyên văn, không cắt)

Mục đích: ECG không lặp lại sai lầm đã trả giá ở dự án trước. **Nội dung được sao nguyên văn**; chỉ ghép hai nhánh
(không sửa chữ). Áp dụng cụ thể cho ECG: `docs/OPS_PLAYBOOK.md` (bài học → cơ chế trong code ECG).
Tra cứu theo ID: `grep -rn "QL-A51" knowledge/` rồi `sed -n 'a,bp'` đúng đoạn (T1: không mở cả file dài).

## Nguồn (repo `lhaochen118-ship-it/Quantization-AI-`, lấy ngày 2026-12-11)
| Thư mục ở đây | Nguồn | Ghi chú |
|---|---|---|
| `hmm_experience/` | nhánh mặc định `hmm_experience/` (gồm `src/`) | 108 bài học vận hành (01_…), 72 bài học phương pháp + template (02_…), mã nguồn HMM |
| `experience_faults/` | nhánh `17` + phần QR-A01…QR-A04 của nhánh `claude/adoring-knuth-kq9at3` | `experiences_kaggle_platform.md` = hợp nhất (nhánh 17 + QR-*), `experiences_GPU.md` lấy bản adoring-knuth (là tập lớn hơn) |
| `experience_good/` | nhánh `17` | giống hệt hai nhánh |
| `quy_tac_van_hanh/01_GPU_CPU_KAGGLE.md` | nhánh `17` | quy tắc GPU/CPU/tài khoản (RTX 35 phút, 5 lần → đổi tài khoản, không L4, 2 GPU + 5 CPU) |
| `quy_tac_toi_uu/` | nhánh `17` (có T8–T10) | T1–T10 + CHECKLIST |
| `templates/` | nhánh `17` | decision log, experiment card, hypothesis card, reviewer checklist |
| `ref_code/qlab/` | nhánh `17` `experiments/qlab/*.py`, `ops/`, `probes/` | orchestrator cũ (696 dòng), release.py, build_jobs.py, test_orchestrate_policy.py … (tham khảo; ECG dùng `ops/kq.py`) |
| `ref_code/qlab_docs/` | nhánh `17` `experiments/qlab_docs/` + `experiments/README.md` | LESSONS_LEARNED, HANDOFF, kết quả theo phiên bản |
| `ref_code/research_ops/` | nhánh `adoring-knuth` `research/ops/` | `kq.py` (launcher gọn, nền của `ops/kq.py` ECG), `state_anon.json` |
| `ref_code/hmm_ref/` | nhánh `17` `sources/hmm_develop/hmm_ref/` | lập lịch GPU/CPU của HMM (`sched/`), công cụ, tài liệu |
| `ref_docs/` | nhánh `17` `docs/04_…`, `05_…`, `06_agent_operating_manual.md`, `CLAUDE.md` (hai nhánh) | giao thức thực nghiệm, sổ tay agent |
| `findings/` | nhánh `17` `positive_findings/`, `negative_findings/` | ví dụ cách ghi kết quả dương/âm |

Không sao: kế hoạch/kết quả số riêng của dự án lượng tử hoá (`plan_v*.json`, `results_v*.json`, PDF kế hoạch,
handoff zip) — không có giá trị vận hành cho ECG.
Bảo mật: đã quét `KGAT_…` và tên tài khoản Kaggle của ECG — không có. Tên tài khoản trong file gốc đã ở dạng ẩn danh.

## Đọc gì trước (theo việc)
- Đẩy job Kaggle / GPU RTX: `quy_tac_van_hanh/01_GPU_CPU_KAGGLE.md` → `experience_faults/experiences_kaggle_platform.md`
  (QL-A17…A20 grant/metadata, QL-A51 NO_GPU, QL-A59 slot lệch, QR-A01…A04).
- Chia luồng CPU/RAM trong phiên: `experience_faults/experiences_threads.md`, `experience_good/experiences_threads.md`,
  `hmm_experience/01_KINH_NGHIEM_VAN_HANH.md` (HMM-OPS-44…63).
- Tối ưu thời gian/token: `quy_tac_toi_uu/README.md` + `CHECKLIST.md`.
- Phương pháp (khoá giao thức, thống kê, baseline công bằng, ablation): `hmm_experience/02_KINH_NGHIEM_PHUONG_PHAP.md`,
  `experience_good/experiences_research_method.md`, `experience_faults/experiences_research_method.md`.
- Tiến trình/handoff: `experience_faults/experiences_process.md` (QL-A57 container bị thu hồi, QL-A60 không sleep).
