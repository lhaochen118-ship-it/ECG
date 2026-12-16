# HANDOFF V6.0 — SABER (2026-12-15)

Dành cho chat/agent tiếp theo. Thứ tự đọc: file này → `STATUS_V6.md` (56 test) → `FINAL_REPORT_V6.md` → `results/<job>/REPORT.md`
→ `NEXT_BATCH_IDEAS.md` → `OPS_RULES_V6.md`.

## 1. Bối cảnh
- Chủ dự án gửi gói `ECG_SABER_Research_Execution_V6.0`, kèm lệnh: "Chạy đi, áp dụng mọi quy tắc tối ưu".
- Đặc tả gốc nằm trong `spec/`, gồm SPEC, METHOD_AND_THEOREMS, PSEUDOCODE, registry 56 test, reference core.
- Quy tắc mới (D-028):
  - Màn hình chỉ hiện tiến độ %. Xong thì báo số test tích cực/tiêu cực.
  - Ý tưởng mới ghi vào `NEXT_BATCH_IDEAS.md`. Không dừng lại để hỏi.
  - Chỉ hỏi khi có lỗi môi trường hoặc cần thêm acc Kaggle.
- Ý tưởng chính của SABER:
  - F đóng băng, huấn luyện trên H. Residual G chỉ học trên S.
  - 4 bin equal-mass theo F-score, cộng 2 bin OOS luôn tắt. Có support gate.
  - Mỗi bin dùng betting e-process trên D = loss(F) − loss(F + a·clip(G)).
  - Phạt dịch phân phối κ = B/2·(e^{L_w h}−1) (Grüss). Tập khối lượng target theo CP, rồi giải LP robust để ra LCB_T.
  - Deploy khi và chỉ khi trạng thái là CERTIFIED_IMPROVEMENT.

## 2. Hạ tầng (code ở `research_v6/`)
- `common/`: core, betting_cs (CS dạng batch), target_mass, lock, analysis.
- `saber/`: certificate, local_patch, path_only_builder, partition, synth, pipeline.
- `experiments/`:
  - `run.py` là runner chung: resume được, raw JSONL append-only, thanh %, full bắt buộc có lock.
  - Mỗi wave một module: `w0_audit`, `w1_correctness`, `w2_synthetic`, `w3_development`. `w4_confirmation` chưa viết vì W4 bị chặn.
- Lock (`common/lock.py`) hash protocol, analysis, global_config, `common/*`, `saber/*` và module của job.
  - Thêm file mới vào common/ hoặc saber/ sẽ làm vỡ lock cũ. Code mới nên đặt trong experiments/.
- Chạy cục bộ 4 worker: W2 mất khoảng 3,8 giờ, W3 full khoảng 4,5 giờ. Không dùng Kaggle, vì toàn CPU và việc dựng data/code offline tốn hơn thời gian tiết kiệm được.
- Kiểm tra đầy đủ: `python research_v6/tools/audit_v6.py` → `AUDIT_CHECKLIST_V6.md`.

## 3. Kết quả (đều ở level full)
- **W0-AUDIT:** gate PASS. C0-06 PARTIAL_PASS (bỏ T8/T9).
  - mercedes_benz và allstate_claims không còn "untouched".
  - Còn untouched: superconductivity, physiochemical_protein, grid_stability, cpu_activity.
- **W1-CORRECTNESS:** 20/20 PASS.
- **W2-SYNTH:** 16 PASS, 3 REPORTED, 1 FAIL (**S1-19**: 2/2000 chứng nhận với G≡.001).
  - **Gate FAIL ở mass_coverage_all**: 3/49 design vượt ngưỡng từng design. Miss gộp .0211 < δ, nên đây là lỗi đa kiểm định của luật gate.
  - Hợp lệ: chứng nhận sai ≤ 2/5000 ở mọi null.
  - **WLTT** (weighted LTT) mất hiệu lực khi có tilt trong bin: 99,6% chứng nhận sai.
  - SABER có power 0 khi có tilt trong bin (κ quá lớn).
  - Concept drift .8: mọi phương pháp chứng nhận sai 100%.
  - S1-14: SABER ≫ S_pointwise.
- **W3-DEV:** 3 PASS, 3 REPORTED, gate FAIL.
  - Ở L_w=.25, SABER chứng nhận 0/100 unit.
  - Ở L_w=0: temporal 100%, IID 0–20%.
  - Retrain đơn giản thắng gấp 5–50 lần trên IID. Recency retrain và ScoreStop thắng trên temporal.
  - Lesion SABER_local_no_cert có gain dương trên 10/10 task-design, tức patch có ích nhưng chứng nhận quá bảo thủ.
- **W4:** NOT_RUN vì gate W2 và W3 đều FAIL. Bỏ claim temporal theo đặc tả.
- **Tổng 56 test:** 44 PASS · 6 REPORTED · 1 PARTIAL · 1 FAIL · 4 NOT_RUN.

## 4. Sai lệch / amendment (đầy đủ)
- W1:
  - Clip round-off trong CS. Raw trước khi sửa lưu ở `raw/smoke_prefix_roundoff`.
  - A0-14 FAIL ở screening, PASS ở full.
  - Lỡ sửa file đã khoá; đã hoàn nguyên.
- **W2-A1:** tăng tốc S1-16 bằng `cert_time` (0/540 khác biệt), khoá lại trước screening.
  - S1-08 FAIL ở screening, PASS ở full. Có `SCREENING_RESULT.md` ghi trước khi chạy full.
- D-029: giữ nguyên gate W2 FAIL, không đổi luật.
- D-030, amendment **W3-A1**: dung sai round-off tương đối trong `common/betting_cs.py`.
  - Screening có 9/50 unit lỗi với |y| lớn.
  - Đầu ra trùng bit-for-bit ở mọi chỗ trước đây không lỗi.
  - Cấp lại mọi lock; lock cũ lưu ở `LOCK_pre_W3A1.json`.

## 5. Giả thuyết
- H-V6-1: nguyên nhân chính khiến SABER thiếu power trên dữ liệu thật là κ tính theo h_j trên thang F-score chuẩn hoá. Bin rìa rộng nên κ lớn hơn L. Bằng chứng: L_w=0 thì temporal chứng nhận 100%.
- H-V6-2: trên IID, nguyên nhân là α bị chia mỏng (4 bin × 4 scale), cộng với n_V nhỏ mỗi bin. Bằng chứng: LTT_global (một giả thuyết) deploy 7/10 trên california/qsar, còn SABER L_w=0 chỉ 2/10 và 0/10.
- H-V6-3: khi nhãn không khan hiếm, chứng nhận cập nhật trên F đóng băng không thắng được retrain. V5 E3b và V6 W3 cho cùng kết luận. Lợi thế, nếu có, chỉ ở chế độ rất ít nhãn (S1-11, S1-14).

## 6. Suy luận
- **Validity có thật.** Dưới tilt hoặc khi vượt L_w, SABER an toàn, còn WLTT thì không. Đây là đóng góp dương rõ nhất (W2).
- **Giá của validity là power.** Với L_w cố định .25 trên thang F-score, dữ liệu thật không qua được.
- L_w là giả định không kiểm chứng được nếu không có dữ liệu. Cần ước lượng L_w (I-04) hoặc đổi thang đo h (I-12).
- Muốn có giá trị thực dụng, phải chuyển sang bài toán mà retrain bị cấm hoặc tốn kém (F đóng băng vì quy định, hoặc nhãn rất ít).

## 7. Hướng phát triển
**Cập nhật 2026-12-16:** đề xuất V7 có chứng minh nằm ở `RESEARCH_DIRECTIONS_V7.md`, dựa trên chẩn đoán D1/D2 (`diagnostics/README.md`). Hai hướng ưu tiên:
- SABER-X: e-process expectile, cận sắc thay cho Grüss.
- CMM: lớp chứng nhận cho retrain.

Danh sách đầy đủ ở `NEXT_BATCH_IDEAS.md` (I-01..I-13), dùng cho lần chạy đồng loạt tiếp theo.
- Ưu tiên:
  1. I-12 + I-02: h theo thứ hạng (rank), bin hẹp.
  2. I-04: ước lượng L_w với δ_w.
  3. I-13: α phân tầng global→bin.
  4. I-01: κ thích nghi theo range.
  5. I-07: luật gate có kiểm soát đa kiểm định.
- Kế đến: I-08 SABER-W, I-09 sentinel concept drift, I-10 hybrid WLTT/SABER, I-03 CS without-replacement, I-05 block e-process, I-06 SABER trên base recency-weighted.
- Khi chạy W4 sau này: dùng 4 task untouched; viết `experiments/w4_confirmation.py` cùng protocol mới và khoá trước khi chạy.

## 8. Vận hành
- Quy tắc: `OPS_RULES_V6.md`, CLAUDE.md, D-028.
- Commit/push lên nhánh `claude/amazing-fermi-6xlnop`. Merge vào main cần lệnh cho phép chính xác của chủ dự án.
- Raw W2 full nặng 85 MB; GitHub cảnh báo nhưng chấp nhận.
- Lưu trữ hội thoại: `docs/chat_archive/SESSION_2026-12-15_V6.md`.

**Cập nhật 2026-12-16 (sau V7):** V7 đã chạy xong — kết quả `research_v7/STATUS_V7.md`, `research_v7/HANDOFF_V7.md`; phân loại lại các FAIL của V6 theo thang D-033: `research_v7/RECLASSIFICATION_V7.md`.
