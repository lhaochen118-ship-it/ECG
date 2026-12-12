# Kinh nghiệm lỗi — dự án ECG / EGC v2.0 (2026-12-11 → 12-12)
Chi tiết và ngữ cảnh: `docs/HANDOFF.md` §10, §10b. Mỗi mục: lỗi → hậu quả → cách xử lý/phòng.

- **ECG-OPS-01** Hàng đợi CPU trên tài khoản đã vào RTX bị kẹt (QR-A01 tái diễn): e03 4 kernel CPU QUEUED > 25 phút, e01 1 → `cpu_bad`, mọi CPU dồn qua e02. Phòng: probe J0.CPU mỗi tài khoản, đổi tài khoản tự động.
- **ECG-OPS-02** Timeout RTX quá ngắn (35 phút) → huỷ/đẩy lại mất chỗ hàng đợi (J2.1c 3 lần, J3.3 4–5 lần). Chủ dự án nâng 60 phút (`Q_TIMEOUT`).
- **ECG-OPS-03** e01/e02 xin RTX chỉ nhận máy CPU (NO_GPU, QL-A51) dù đã thử nhiều lần → TIER-COOL; cuối cùng đổi sang T4 (e02 T4: lần 1 huỷ sau ~60 phút, lần 2 được cấp trong ~1 phút).
- **ECG-OPS-04** Probe RTX của tài khoản mới e04–e07 (kể cả e07) xếp hàng > 1 h không được cấp; chỉ kernel đua J3.3 trên e07 được RTX trong 54 s. Nguyên nhân cấp phát chưa rõ ("khan theo giờ" là phỏng đoán); chạy đua nhiều tài khoản (D-017) hiệu quả.
- **ECG-OPS-05** Chạy đua: bản gốc vẫn bị đẩy lại sau khi bản thắng xong (09:01:47 → 09:02:53) vì drop chưa được đặt kịp → kernel thừa RUNNING không được huỷ. Phòng: khi bản đầu tiên DONE, tự động đặt drop cho mọi bản cùng job trong cùng chu kỳ.
- **ECG-OPS-06** Giới hạn nền 2 h giết loop; giới hạn sử dụng 5 h chặn tự khôi phục (loop chết 19:42, bật lại 22:09). Phòng: send_later ngay trước mốc 2 h; mọi job đẩy sẵn trước khi dừng.
- **ECG-OPS-07** `pgrep -f "ops/kq.py loop"` tự khớp chính lệnh chờ → tưởng loop sống. Dùng `ps -eo pid,etime,cmd | grep "[k]q.py loop" | grep -v "bash -c"`.
- **ECG-OPS-08** Script kernel 994 KB vượt chặn 900 KB (QL-A33): chỉ đóng gói dữ liệu của chính job; dữ liệu lớn qua dataset @ASSETS (phiên bản mới phải "ready" trước khi đẩy).
- **ECG-OPS-09** PUSHFAIL: ref dataset phải "{owner}/{slug}"; loop chạy code cũ đẩy nguyên văn "@ASSETS". Đổi code kq.py → stop → chờ thoát → bật lại (plan.json thì tự nạp).
- **ECG-OPS-10** Trần 2 phiên GPU/tài khoản chạm ở e03 khi probe + job cùng chạy.
- **ECG-OPS-11** tabpfn lỗi import với sklearn 1.10 (`is_pandas_df`) → venv sklearn < 1.8; scipy arff không đọc STRING → liac-arff.
- **ECG-OPS-12** `results/raw` không được đóng gói vào kernel → job cần dữ liệu cũ (J3.3) phải đóng băng đầu vào thành JSON trong repo.
- **ECG-OPS-13** Merge nhận shard theo họ `<prefix>-sKofN`; thư mục đặt tên khác (bản đua `-e07`) bị bỏ qua → đổi tên (ghi DECISIONS).
- **ECG-METHOD-01** Chạy từ code chưa commit ("-wip"/"-dirty") → 8/10 job gate có version gap ở J3.3. Luôn commit trước khi đẩy.
- **ECG-METHOD-02** Ước lượng chi phí registry dư ~100–200× (GPU thực ≈ 20 phút vs ≈ 60 GPU-h) → kế hoạch "thiếu GPU" sai; đo smoke trước khi lập lịch.
- **ECG-METHOD-03** Luật "có ý nghĩa" bằng CI bootstrap percentile trên 3–9 ô gắn nhãn cho chênh lệch 1e-15–1e-7 (J2.1c, J3.4, và G2 'EGC-TFM tốt 1/20' = healthcare 1.2e-7); sai số loại I thực 25 %/13 %/11 % ở 3/6/9 ô → số ô tối thiểu + kiểm định dấu/hoán vị + margin tuyệt đối.
- **ECG-METHOD-04** Luật Holm trên Wilcoxon 7 bộ × 5 biến thể không bao giờ bác bỏ được (p ≥ 0.078) → kiểm tra power của luật trước khi khoá.
- **ECG-METHOD-05** Job đầu cơ (J3.2) được merge và đọc trước khi gate cha (G2) quyết → khoá merge của job spec cho tới khi gate cha có kết quả.
- **ECG-METHOD-06** Tài liệu/docstring nhắc test không tồn tại (`tests/test_memory_tfm.py`) → mọi tuyên bố "có test" phải kiểm bằng `ls`/`git log` trước khi ghi.
- **ECG-METHOD-07** Bộ so sánh tái lập tự viết (J3.3) có lỗi khoá/thứ tự/trường bỏ qua → chạy nó trên hai bản giống hệt trước khi dùng làm gate.
