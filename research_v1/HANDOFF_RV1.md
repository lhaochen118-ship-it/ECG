# research_v1 — HANDOFF đầy đủ (phiên 2026-12-12 → 13)

Tài liệu chuyển giao cho phiên/agent sau. Gom mọi kết quả, bài học vận hành, giả thuyết, suy luận và hướng đề xuất
của phiên chạy gói `ECG_Research_Handoff_V1.1` (runbook: `research_v1/agent_runbook/`). Nhánh làm việc:
`claude/determined-noether-885alh`; nhánh lịch sử `claude/egc-stronger-memory` không bị sửa; loop cũ
(`ops/kq.py loop`, D-014) **không** bật lại.

Đọc theo thứ tự: file này → `STATE_RV1.md` (điểm tiếp tục) → `WAVE0_REPORT.md` → `WAVE1_SUMMARY.md` → báo cáo
12 điểm của từng job ở `jobs/<ID>/<ID>_REPORT.md` (bảng số: `*_TABLES.md`, phán quyết máy đọc: `verdict.json`).

---

## 1. Yêu cầu của chủ dự án (nguyên tắc đã áp dụng)
- Triển khai kế hoạch trong zip: Wave 0 (G0-A..G0-D) → Wave 1 screens D01-S..D12-S (độc lập) → Dxx-D ngay khi
  screen PASS → Wave 3 xác nhận chỉ 2–4 hướng.
- Tự dựng môi trường/mạng, không hỏi lại; chạy tự động ~8 h (từ ~15:50 UTC 12-12), tiết kiệm token nhưng không
  hy sinh độ chính xác. Nếu chạm giới hạn sử dụng 5 h thì tạm dừng và tự chạy tiếp khi reset (heartbeat `send_later`).
- Mỗi tài khoản Kaggle chỉ chạy **1 job GPU** cùng lúc (chạy dày → vào hàng đợi).
- 13-12: chủ dự án chọn Wave 3 cho D04 + D10 (D-020) và yêu cầu lưu mọi thông tin hữu ích lên repo, không sót.
- Bất biến của gói: không dùng holdout lịch sử làm xác nhận mới; không tune trên test; screen 3 seed, xác nhận 5–10;
  đơn vị suy luận là dataset/group; screen ≤ 3 mức cho mỗi siêu tham số chính; 1 smoke trước mỗi full screen;
  giữ mọi kết quả âm/không kết luận; phân biệt lỗi cài đặt với kết quả âm; tách certified/refit/base; không
  claim bảo đảm Huber cho RMSE, không claim IID cho dữ liệu nhóm/thời gian; tôn trọng giấy phép (TabPFN-3.5,
  LimiX-2 chỉ đánh giá, không distill); không claim SOTA/novelty từ screen; báo cáo 12 điểm (runbook §18) sau
  mỗi screen.

## 2. Môi trường (container không bền — dựng lại nếu container mới)
- venv `/home/user/venv-rv1` (khoá: `research_v1/environment.lock`): torch 2.15 CPU, tabicl, pytabkit, catboost,
  lightgbm, xgboost, openml, kaggle, tabpfn 10.3. **tabpfn hỏng với sklearn 1.10** → overlay sklearn 1.9.1:
  `PYTHONPATH=/home/user/tabpfn_overlay` (cục bộ) / `/kaggle/working/sk19` (Kaggle, cài `--no-deps --target`).
- Trọng số `/home/user/rv1_weights` (+ SHA256SUMS): tabicl clf/reg v2-20260212, tabpfn-v3.5-20260909 (+ multiclass).
- Dữ liệu: `/home/user/rv1_data/raw/<slug>.parquet` + splits (ngoài repo); manifest trong repo
  `jobs/G0-D/dataset_manifest.csv` (45 task, partition screen/confirm, hash, licence, split rule).
- Môi trường cloud "ecg": mạng mở cho HF (+ us.aws.cdn.hf.co), OpenML, kaggle.com, api.kaggle.com, pytorch.
- Bí mật: scratchpad `secrets/accounts.tsv` (chmod 600; alias e08–e13), `secrets/hf_token`. Quét trước mỗi commit:
  scratchpad `bin/secret_scan.sh` (KGAT_ + tên tài khoản thật). **Token đã được dán qua khung chat → nên revoke/đổi
  sau khi xong.** Scratchpad mất khi container mới → phải xin lại token.
- Kết quả Kaggle kéo về `/home/user/rv1_kaggle/<job>_<alias>/` (ngoài repo); bản chạy hỏng để ở `.../failed/`.

## 3. Kaggle — cách chạy và bài học vận hành
Launcher `research_v1/ops/kpush.py`:
`python research_v1/ops/kpush.py push <alias> <job> <entry.py> --gpu rtx --data research_v1/jobs/G0-D/dataset_manifest.csv --datasets ecg-rv1-core,ecg-rv1-tabpfn35`
; `status <alias> <job>` ; `pull <alias> <job> <dir>` ; `mine <alias>` ; `dataset ...` (upload).
Dataset riêng tư: `ecg-rv1-core` (565 MB: wheels, data, trọng số TabICL), `ecg-rv1-tabpfn35` (1.7 GB). Có trên
e08, e10; upload lên e11 cho output mơ hồ (chưa xác minh); e12/e13 chưa dùng.
Mẫu entry Kaggle: `jobs/G0-C/kaggle_g0c.py`, `jobs/D02-S/kaggle_d02.py` (tìm assets trong /kaggle/input, pip offline
`--no-index --find-links`, overlay sklearn 1.9.1 cho tabpfn, đặt RV1_DATA_DIR/ECG_ASSETS/RV1_WEIGHTS/RV1_MANIFEST,
fail-fast nếu thiếu manifest).

Bài học (đều đã thành cơ chế trong code):
1. **RTX PRO 6000 bắt buộc internet OFF** (push với internet → HTTP 400); `competition_sources: generalist-gaming-agent`;
   mọi tài sản phải đi qua dataset riêng tư.
2. **Bug bundle đường dẫn tương đối**: `--data` tương đối bị đóng gói thành basename → manifest thiếu → toàn bộ
   hàng IMPLEMENTATION_FAILURE (G0-C v1 trên e10 và e08). Sửa: `os.path.abspath` trong `bundle()` + entry
   `RV1_FATAL manifest missing` exit 4 trước khi tốn GPU.
3. `kpush.py mine` từng in display name thật của tài khoản → đã sửa chỉ in slug kernel + thời gian chạy.
4. Hàng đợi RTX chờ 1–2 h (có lúc probe chờ > 1 h dù tài khoản trống). Thêm tài khoản không làm nhanh hơn — nghẽn ở
   phía Kaggle. Cách chống: đẩy cùng job lên 2 tài khoản để "đua", dùng bản xong trước; bản kia giữ làm bản lặp.
   kpush không có lệnh huỷ kernel.
5. Kernel RTX có 48 CPU → job CPU nặng (D10 null 30k unit: 392 s; D04-D 900 unit: 1,096 s) chạy trên kernel RTX
   nhanh hơn nhiều so với container 4 vCPU.
6. Watcher nền bị harness giết ở ~2 h → vòng `for i in 1..11; status; sleep 600` rồi `pull`; khởi động lại nếu job
   còn chạy. Không `sleep` trong turn (bị chặn) — dùng lệnh nền hoặc `send_later`.
7. Kernel của dự án khác trên cùng tài khoản: không đụng (chỉ tiền tố `ecg-`).
8. Kaggle rate limit khi poll dày → poll 10 phút/lần.
9. Một kernel bị crash cả pool vì 1 unit ném lỗi (D10 v1: HuberLoss delta = NaN vì S rỗng — xem §5 D10-S) → mọi sim giờ bọc từng unit,
   ghi hàng `IMPLEMENTATION_FAILURE` kèm traceback, resume theo unit.

Bài học cục bộ:
- Trên container 4 vCPU: 1 BLAS thread/worker, process pool `spawn`, ghi jsonl từng unit + resume.
- **Đừng giết tiến trình chính khi thấy CPU 0 %**: pool chính ngồi chờ, worker mới là nơi chạy (D03 T05_d200 mất
  phần đang tính khi restart nhầm). Kiểm tra worker bằng `ps ... | grep spawn`.
- File raw đang ghi dở → `.gitignore` (hook "untracked files" báo liên tục); khi phân tích xong `git add -f`.
- Cảnh báo FutureWarning `LogisticRegression C` → lọc warnings.

## 4. Wave 0 — tất cả PASS (chi tiết `WAVE0_REPORT.md`)
| Gate | Kết quả | Điểm chính |
|---|---|---|
| G0-A | PASS | 31/31 test; EGC bitwise = `ecl/_reference` (6 ca); tất định cùng máy; 10 edge case (lớp hiếm → lỗi hợp đồng rõ ràng; sửa crash EGCClassifier lớp hiếm); test tích hợp TabICL v2 thật (RC-09 trước đây thiếu); G0-A-06 GPU: TFMMemory batched = stock (rel 1e-3, max abs 5.1e-4). Tôi viết sai assertion 2 lần trong test mới — đã sửa, log giữ trong raw/. |
| G0-B | PASS (thiết kế đã claim); power INCONCLUSIVE | 22,000 unit null. Tiêu chí chính đổi (trước khi khoá) thành "hợp nhất VÀ cải thiện thật trên đơn vị mới độc lập ≤ 0". RC-04 xác nhận: split trùng lặp theo hàng → row e-process 54 % hợp nhất sai, bootstrap 76–84 %; split theo nguồn + e-process theo nguồn 0/2000 và vẫn hợp nhất 93 %. Power: e-process so với memory reference phát hiện cải thiện thật ≤ 1.6 % ngay cả ở hiệu ứng lớn nhất (memory reference hấp thụ phần lớn cải thiện). |
| G0-C | PASS (có sai lệch ghi rõ) | Kaggle e10 v2: 620 hàng (565 ROW, 54 NOT_RUN, 1 FAIL). Rank trung bình 23 task: TabPFN-3.5 1.48 (16 thắng), TabICL 2.70, CatBoost 3.22, XGBoost 4.09, LightGBM 4.43, RealMLP 5.09. EGC (cap 2,000 dòng) thua baseline tốt nhất 15/16 task, thắng electricity_nsw (0.651 vs 0.707). Kumo không khả dụng (API/internet); LimiX-2 chưa tích hợp. CatBoost: NaN trong cột phân loại tách thành mức riêng (sửa). Chỉ có 2 task hồi quy IID ở partition screen (task thứ 3 chỉ ở confirm). |
| G0-D | PASS | 45 task (23 screen / 22 confirm), 6 regime, manifest hash/licence/card; 46 dataset lịch sử niêm phong. |

Ràng buộc mang sang Wave 1: (1) partition confirm (22 task) không đụng tới Wave 3; (2) **mọi arm của một so sánh
chạy cùng nền tảng + số thread** — GBDT bit-identical giữa máy, nhưng EGC/KernelMemory KHÔNG (18/100 unit EGC, 9/51
memory khác; pbcseq seed 0 EGC logloss 0.816 cục bộ vs 0.684 Kaggle; nghi do BLAS/thread làm lật lựa chọn rời rạc);
(3) phạm vi EGC: binary/regression, d ≤ 300, n_train ≤ 2,000 (fit trung vị 13 phút ở 2,000 dòng/1 core) — ngoài phạm vi
ghi NOT_RUN; (4) hướng nào claim "certified improvement" phải báo power; (5) giấy phép TFM chỉ đánh giá.
Lỗi hợp đồng: creditcard_fraud seed 1 — cap 2,000 dòng chỉ còn 1 dương → nên subsample phân tầng (đổi là thay protocol).

## 5. Wave 1 — kết quả từng hướng (protocol khoá bằng commit trước full run)
| ID | Commit khoá | Nơi chạy | Phán quyết |
|---|---|---|---|
| D02-S retrieval cho TFM | 99e1708 | Kaggle e08 RTX | **FAIL** |
| D03-S hình học memory kiểu hỗn hợp/ARD | 8aa7f37 | cục bộ | **FAIL** (5/8, cần 6/8) |
| D04-S cơ chế ẩn chiều thấp | aaaaa08 | Kaggle e09 + cục bộ | **PASS** |
| D04-D hiệu quả mẫu / nhận dạng | 5390af7 | Kaggle e09 | **PASS** (với M1-ms) |
| D05-S học bất biến | 1ba2bb7 | cục bộ | **FAIL** |
| D06-S thích nghi theo loại shift | cb4ebc6 | cục bộ | **INCONCLUSIVE** |
| D09-S nén context TFM | 0283448 | Kaggle e10 RTX | **FAIL** |
| D10-S chứng nhận cấp đơn vị | bc59a41 (+amend) | Kaggle e10 + cục bộ | **PASS** (screen) |
| D11-S học liên tục khả hồi | 6b9c63b | cục bộ | **INCONCLUSIVE** |
| D01, D07 | — | — | chưa chạy |
| D08 | — | — | bị chặn (PySR cần Julia, không có offline) |
| D12 | — | — | chỉ thăm dò (runbook: < 30 task phù hợp → exploratory; nên ≥ 40 task/≥ 4 domain; có 23) |

### D02-S — FAIL
Budget 512: M1 (relevance+MMR) vs random B1 −2.0 % [−9.1, +5.0]; M2 (+coverage) −18.8 % [−59.4, +21.8]. M1 thắng kNN (B2)
+5.0 % [+0.8, +9.1] (budget 128: +8.0 %), kNN thua random (−7.8 %). M1-randRel ≥ M1 → relevance vô ích, diversity mới có
tác dụng. Quota lớp sửa rare-class collapse (tỉ lệ ≥ 0.98) nhưng làm logloss creditcard tăng 2–5×. M2-qIndep tệ nhất.
B0 full pool tốt nhất trên mọi ca IID/rare. B3 (attention retrieval) NOT_RUN — TabPFN/TabICL không lộ attention.
moneyball/pbcseq: pool < 2,048 nên budget 2,048 = full. Bài học smoke: test giữ nguyên prevalence biến ca rare thành
prior-shift → subsample test về prevalence pool; quota tràn → lớp lớn nhất hấp thụ.

### D03-S — FAIL nhưng tín hiệu mạnh cho hồi quy
M1 = ARD-RBF (length scale học bằng GP marginal likelihood trên 400 dòng) trên ma trận NumericPrep; KRR λ chọn LOO
cùng lưới với KernelMemory. M1 < B0 ở 5/8 ô T06 (luật 6/8); runtime 2.76× B0, bộ nhớ ≤ 979 MB (đạt). Trên hồi quy
M1 thắng cả LightGBM: bike_sharing 126.9 vs 139.1 (n=500), 125.2 vs 130.5 (n=5000); diamonds n=5000 648 vs 706;
moneyball 24.3 vs 27.4 / 23.8 vs 26.5. Thua: diamonds n=500 (953.8 vs 917.1), kick nhị phân (Brier 0.1235 vs 0.1031;
0.0972 vs 0.0905). Chẩn đoán tổng hợp: ARD sửa lỗi chiều không liên quan/thang đo (T01 0.78 → 0.30, tốt hơn LGB);
M1-iso (băng thông toàn cục học được) không giúp → lợi ích đến từ thang đo theo từng đặc trưng; T02 cần one-hot ARD;
T03_mnar cần indicator thiếu (0.35 vs 0.52); T05 d=50/200: GP 400 dòng không tìm ra 2 chiều liên quan (Gower B1 tốt hơn
nhưng thua cây). Chi phí GP: 600 s ở d=200, 59 s ở kick n=500. Nyström 1,000 landmark: thời gian ÷2, RMSE +5.7 %.
Gower thất bại khi thiếu dữ liệu mang tín hiệu (T03) và trên moneyball.

### D04-S — PASS (chỉ tổng hợp)
M1 = f(x)=g(Bᵀx) (projection học + MLP head, group-lasso). G01 n=4,096 +56.2 % [49.2, 63.2] vs RFM; G05 n=4,096 +27.5 %
[10.6, 44.3] vs LightGBM; capture 0.998/0.987 (chance 0.02). Cơ chế: projection học (random projection tệ hơn 91–93 %),
head phi tuyến (head tuyến tính tệ hơn 91 %); sparsity không cần. Thất bại: n nhỏ (G05 n=1,024 −332 %), d=500 (capture
0.006), dữ liệu thật không lợi (bioresponse 0.563 vs 0.453; ova_breast 0.140 vs 0.131), santander phân kỳ (RMSE 5.7e10
vs 6.8e6, projection không clip input với feature đuôi nặng). Smoke fix trước khoá: không early-stop trước bước 500 +
init B trực chuẩn (tránh plateau XOR).

### D04-D — PASS với M1-ms (5 lần khởi tạo)
900/900 unit. (a) n90 của M1/M1-ms ≤ baseline subspace tốt nhất 4/4 generator; (b) G01/G05 n ≥ 4,096: M1-ms rủi ro thấp
nhất, cận dưới t 95 % > 0 (G01 vs RFM +0.12/+0.038 MSE; G05 vs LightGBM +0.051/+0.046). M1 đơn khởi tạo KHÔNG đạt (b)
trên G05 (LightGBM 0.176 vs 0.596). **Suy luận: thất bại n nhỏ chủ yếu do tối ưu** (G05 n90 8,192 → 4,096; capture
n=2,048 0.34 → 0.79; G06 n=512 0.24 → 0.75; sd seed đơn khởi tạo 0.30–0.52). Giới hạn thống kê thật: không ai tìm ra B ở
G05 n ≤ 1,024, G07 (d=500) n ≤ 2,048; head trên B thật đạt sàn rủi ro từ n=512 → khoảng cách còn lại là ước lượng
subspace. G06 (đối xứng xuyên tâm): SIR capture ≈ 0.015 (đúng dự đoán), SAVE n90 4,096, M1 = MLP-OPG n90 1,024 (hoà).
RFM mạnh nhất ở d ≤ 200 nhưng sụp ở d=500. n=8,192: M1/M1-ms cách sàn oracle 3–12 %.

### D05-S — FAIL
Loại đặc trưng có độ dốc y~x khác nhau giữa môi trường (F-test). Không dataset nào đạt luật. Lý do: kiểm định độ dốc
biên quá yếu — với đặc trưng giả x_s, độ dốc ≈ s/(s²+1) gần như bằng nhau giữa môi trường (s=1.5,1.2,0.9) → chỉ loại
được 2/3 seed T01, 1/3 seed T02; khi loại được thì lợi lớn (T02 seed 2 +87.7 %). T03 (cơ chế trôi, không gate) +27.8 %
[21.2, 34.3] — nhãn môi trường giúp khi cơ chế trôi. moneyball: loại nhầm đặc trưng có tín hiệu. T05 loader bỏ cột
năm → môi trường = khối 365 ngày theo thứ tự thời gian.

### D06-S — INCONCLUSIVE
Covariate −2.6 % vs B1 (FAIL), label −6.1 % vs B2 (FAIL), concept +3.5 % [1.2, 5.8] (< 5 %). 0 báo động giả, ECE trong
ngưỡng. Density-ratio weighting làm tệ hơn; recalibration Platt fit trên holdout trước shift phá hiệu chỉnh prior
(M1-noRecal tốt hơn 8.4 %); kiểm định loại shift không tách được X-shift và Y-shift (alarm "XY" mọi khối). Smoke fix:
Platt in-sample → fit trên regime holdout H. Nếu mở lại: label-shift với tập recal khớp prior đã hiệu chỉnh (protocol mới).

### D09-S — FAIL
Budget 25 %: M1 ≤ 1 % trên pbcseq (+0.15 %), moneyball (−0.50 %), electricity (−7.0 %), tiết kiệm thời gian chỉ ở 2 task
nhỏ; recall lớp thiểu số giảm 19.9 điểm (kick), 7.2 (click) > 5 → FAIL. Nguyên nhân: farthest-first lấp slot bằng điểm
đa số ngoại biên; M1-noDiv (cùng quota, lấp ngẫu nhiên) giữ recall → diversity là thủ phạm. Chi phí chọn 6–7 s vs suy
luận full 1.5 s trên RTX. B2 k-center tốt nhất trên diamonds/bank. B1 random không đạt ≤ 1 % ở đâu. Worst-group giảm
(pbcseq −26 %). Sửa trước khoá: vòng M1-noDiv O(n·k) Python → một lượt qua hoán vị (chính xác vì quota chỉ tăng);
cap pool 10,000.

### D10-S — PASS (screen)
M1 = split theo đơn vị + e-process theo đơn vị. Mọi thiết kế claim (N01–N05): 0/2000 hợp nhất sai (Wilson trên ≤ 0.002);
δ=0 ở mức thống kê 0/2000 mọi G. Phản ví dụ: B0 row e-process N02 54 %, B2 cluster bootstrap 77 %, C1 row bootstrap
85 %; B1 (split đơn vị + e-process hàng) vỡ theo ICC/mất cân bằng (0.053 ICC 0.6; 0.076 1:10; 0.133 1:50); ở mức thống
kê row e-process 6.8–9.5 %, row bootstrap ≈ 20 %. Power thấp: δ=0.2 cần G=200 (0.85), δ=0.5 cần G ≥ 100; δ=0.1 không
phát hiện tới G=200. N05_1to50: 114/2000 (5.7 %) IMPLEMENTATION_FAILURE (`HuberLoss delta must be positive`). **Đính chính 13/12: không phải lỗi EGC/MAD** (EGC đã có sàn MAD=0 bằng sd) mà là lỗi harness: split theo đơn vị đưa mọi đơn vị vào V khi đơn vị chiếm 72 % dòng bị bốc cuối (xác suất 1/20 ≈ 5.7 %) → y_S rỗng → median NaN. Đã sửa ở `jobs/G0-B/sim.py` (S không bao giờ rỗng); các rep từng lỗi chạy được, rep đã xong tái lập bit-identical → ca này "partially failed", PASS dựa trên 7 ca còn lại. N06 (phụ thuộc giữa đơn vị) không
claim; M1 vẫn 0 lỗi tới ρ=0.9.

### D11-S — INCONCLUSIVE
Chỉ T04 +6.3 % [2.2, 10.3] đạt luật (cần 2 regime). Lợi đến từ detector xoá replay cũ (+9.1 %); rollback gần như không
kích hoạt, bỏ đi không đổi kết quả; quên nhiều hơn replay thuần. Nếu mở lại: concept lặp với pha dài hơn + ledger
rollback sâu (protocol mới).

## 6. Giả thuyết & suy luận xuyên hướng (không phải claim)
1. **Thống kê cấp đơn vị là đúng, nhưng power là vấn đề chung** (G0-B ≤ 1.6 %, D10 cần ~200 đơn vị cho δ=0.2). Mọi hướng
   "certified improvement" sẽ thất bại vì thiếu power trước khi thất bại vì sai type-I. Đề xuất D10-D: bet thích nghi
   phương sai / predictable mixture theo đơn vị, giữ M1 làm sàn.
2. **Tối ưu quan trọng hơn kiến trúc ở D04**: restart giải phần lớn small-n failure. Khi một phương pháp học subspace
   "thất bại" ở n nhỏ, kiểm restart trước khi kết luận thống kê.
3. **Hình học bộ nhớ hiện tại sai cho hồi quy d ≤ ~30**: ARD theo từng đặc trưng lấp toàn bộ khoảng cách memory→LGB.
   Đây là ứng viên mạnh nhất để cải thiện KernelMemory/EGC (EGC dùng KernelMemory isotropic làm reference) — nhưng
   chưa qua gate và chưa test trong EGC. Với phân loại (hồi quy 0/1 + Brier) thì không.
4. **TFM context: "ít hơn có thể tốt hơn" dưới shift thời gian**: electricity_nsw, mọi context rút gọn thắng full pool
   ở cả D02 (0.62–0.65 vs 0.705) và D09 (−7…−11 %). Giả thuyết: recency/dilution. Cần protocol riêng (bộ chọn theo thời
   gian) và task thời gian mới; không chấp nhận từ các kết quả này. Liên quan: EGC thắng baseline duy nhất cũng ở
   electricity_nsw (G0-C).
5. **Diversity/coverage bằng tay hại TFM**: cả D02 (quota) và D09 (farthest-first) đều phá calibration/recall; random
   context là baseline rất mạnh với TabPFN-3.5 ở pool ≤ 10k.
6. **Phát hiện drift + xả dữ liệu cũ** là thành phần duy nhất có ích ở D06 (concept restart +3.5 %) và D11 (+9.1 % so với
   bỏ detector) — cả hai đều INCONCLUSIVE; có thể gộp thành một hướng "detector + flush" với protocol mới.
7. **Kiểm định biên yếu**: D05 (độ dốc biên) và D06 (test loại shift biên) cùng thất bại vì kiểm định biên không tách
   được cấu trúc mục tiêu → hướng bất biến/shift cần kiểm định có điều kiện.
8. Bug robustness cần sửa trong `ecl/`: (D10: hoá ra là lỗi harness split, đã sửa — không cần sửa `ecl/`); projection D04 cần clip input (santander);
   subsample EGC nên phân tầng cho lớp hiếm (G0-C creditcard). Mọi sửa `ecl/` phải qua `tests/test_equivalence.py`.
9. **(từ D04-C) Lợi thế của subspace học được tỉ lệ với độ "khó" của cơ chế đối với phương pháp cổ điển**: với ≥ 2 hướng
   tương tác/phi tuyến, SIR/SAVE thất bại và M1-ms hơn rõ; với single-index đơn điệu, SIR/MLP-OPG đã đủ. Input phi Gauss
   (H03 đều) làm chậm việc thu hướng thứ hai (capture 0.66 ở 4,096 → 0.96 ở 8,192) dù risk vẫn thấp nhất → phương pháp
   dự đoán tốt trước khi nhận dạng xong subspace; claim "nhận dạng" cần n lớn hơn claim "dự đoán".
10. **(từ D10 đính chính) Lỗi harness có thể giả dạng lỗi phương pháp**: luôn tái hiện unit lỗi trước khi quy nguyên nhân.

## 6b. Wave 3 (13/12, chủ dự án chọn D04 + D10 — D-020)
Protocol khoá 00a08e8: `jobs/D04-C/protocol.md` (4 cơ chế mới H01–H04, n 4,096/8,192, 10 seed, gate Bonferroni 8 ô,
thực tế descriptive trên avocado/beijing/mip), `jobs/D10-C/protocol.md` (4 thiết kế tổng hợp mới C01–C04, 3 null bán
tổng hợp từ cấu trúc nhóm thật của partition confirm, C05 = N05_1to50 chạy lại sau sửa harness, gate Wilson **upper** ≤ 0.05).
Trạng thái chạy: `STATE_RV1.md`. Kết quả sẽ ở `jobs/D04-C/`, `jobs/D10-C/`, tổng hợp `CONFIRMATION_REPORT.md`.
Bài học: trước khi viết nguyên nhân lỗi vào báo cáo, tái hiện unit lỗi (D10: tôi đã ghi nhầm "MAD = 0", thật ra S rỗng).

### Kết quả Wave 3
- **D04-C synthetic: CONFIRMED** (6/8 ô, Bonferroni, 10 seed, 0 lỗi; Kaggle e09). Trượt: H03 n=4,096 (risk thấp nhất nhưng
  capture 0.664 với input đều — phi Gauss), H04 n=4,096 (single-index, MLP-OPG/SIR ngang — đúng như dự đoán từ smoke).
  Lợi thế lớn khi cơ chế có ≥ 2 hướng tương tác/phi tuyến; không đáng kể với single-index đơn điệu. Báo cáo:
  `jobs/D04-C/D04C_REPORT.md`. Phần thật (descriptive) chạy sau D10-C.
- **D04-C real (descriptive)**: M1-ms tệ nhất trên avocado (0.328 vs LGB 0.269), beijing (82.9 vs 74.0), phân kỳ trên
  mip (4e10; MLP cũng 2e9) — đúng kỳ vọng; không đổi phán quyết. M1-ms 430–515 s/fit ở n=10k.
- **D10-C: CONFIRMED** — 17,500 unit, 0 lỗi; M1 0/2000 sai ở cả 7 null (C01–C04, R_medicare/avocado/mip), Wilson upper
  0.0019; C05 (N05_1to50 sau sửa harness) 0/2000, 0 lỗi. Phản ví dụ: C04 trùng lặp B0 23 %, cluster boot 36 %; R_mip B0
  6.2 %, boot 21.5 %; B1 (unit split + row e-process) 4–14 % ở Zipf/medicare/1:50. Lưu ý: R_mip (null X) M1 vẫn hợp
  nhất 12.4 % — tất cả có gain > 0 so với memory reference (reference overfit nhiễu đơn vị ~5 dòng) → bảo đảm là
  tương đối với reference. Báo cáo: `jobs/D10-C/D10C_REPORT.md`; tổng hợp: `CONFIRMATION_REPORT.md`.

### Quan sát smoke Wave 3 (1 unit mỗi thiết kế — KHÔNG phải kết quả)
- D10-C smoke (11 unit, cục bộ): mọi thiết kế chạy, 0 lỗi; C04_dup_imb: B0 row e-process đã hợp nhất (dấu hiệu phản ví
  dụ trùng lặp lặp lại); Y_mip (target thật): M1 hợp nhất với true gain +4.1 trên đơn vị mới → M1 có power trên dữ liệu
  thật có tín hiệu mạnh. Chi phí: ~0.4–2.4 s/unit, medicare ~10 s (nạp pool 163k dòng, cache theo worker).
- Kích thước fresh thực tế: medicare ≥ 4,000 dòng; avocado ≈ 1,020 (54 region, 20 dùng cho S/V); mip ≈ 490 (218 instance).
- D04-C smoke H04 (single-index, input tương quan, n=4,096, seed 0): M1-ms MSE 0.0971 (capture 0.986), MLP-OPG 0.0975
  (0.984), SIR 0.1002 (0.973), RFM 0.1076, MLP 0.114, LightGBM 0.203, oracle 0.0931. → Ở r = 1 các estimator cổ điển
  rất gần M1-ms; ô H04 có nguy cơ không qua gate Bonferroni. Đây là dự đoán trước kết quả, ghi lại để không bị đọc
  ngược sau khi có số.
- Thời gian smoke D04-C cục bộ: M1-ms 85 s/unit ở d=120, n=4,096 (5 restart); toàn bộ synth 640 unit chạy trên Kaggle
  RTX (48 CPU), chạy đua e09 + e08 (cả hai RUNNING lúc 03:24 UTC 13-12).

### Sai lệch đã biết so với runbook (ghi để không bị hiểu nhầm)
- Cấu trúc thư mục: runbook §17 đề xuất `research_v1/results/{positive,negative,...}` và `research_v1/reports/`; thực tế
  mỗi job tự chứa kết quả/báo cáo trong `jobs/<ID>/`, tổng hợp ở `WAVE0_REPORT.md`, `WAVE1_SUMMARY.md`
  (≈ WAVE1_SCREENING_REPORT), `HANDOFF_RV1.md` (≈ DIRECTION_DECISIONS), sắp có `CONFIRMATION_REPORT.md`.
- Schema hàng kết quả (runbook §17: job_id, commit_sha, code_hash, dataset_hash, split_hash, ci_low/high, peak_ram …):
  chỉ G0-A/G0-C có đủ; các sim Wave 1/3 ghi trường tối thiểu (unit, seed, metric, thời gian, status). Provenance thay
  thế: commit khoá protocol + `pip_freeze.txt` + manifest/split hash của G0-D. Muốn đầy đủ phải thêm bước hậu xử lý.
- Plots: chưa sinh (chỉ bảng markdown).
- D10-D (định lý/chứng minh đầy đủ, phản ví dụ, kiểm căn chỉnh) chưa chạy như job riêng: `D10-S/theorem.md` + phản ví dụ
  của D10-S + C05 trong D10-C thay một phần.

### Dòng thời gian (UTC)
12-12 ~14:20 probe Kaggle xếp hàng >1 h · 16:56 G0-C vào hàng đợi e08 · 17:39 G0-C e10 v1 hỏng (manifest) · ~19:13
G0-C e10 v2 chạy · ~21:15 Wave 0 PASS · 21:xx D06/D11 xong · ~22:05–22:31 D02/D04-D/D09 Kaggle xong · 23:30 D03 xong ·
13-12 ~03:05 Wave 3 khoá (00a08e8) và khởi chạy.

## 7. Hướng phát triển đề xuất (cần chủ dự án duyệt)
1. **Wave 3 (xác nhận, chỉ partition confirm, 5–10 seed, protocol mới khoá trước):**
   - **D04** với M1-ms (5 restart) là phương pháp đăng ký; claim giới hạn cơ chế tổng hợp n ≥ 4,096, d ≤ 200 + kiểm
     tra task thật mới (không kỳ vọng lợi).
   - **D10** (lỗi N05_1to50 là lỗi harness split, đã sửa 13/12), kèm báo power.
   - Trạng thái 13/12 (xong): D04-C CONFIRMED (6/8, synthetic); D10-C CONFIRMED. Đề xuất: D10 thành mặc định khi có cột
     nhóm (qua DECISIONS + test tương đương), rồi D10-D power. Bước tiếp sau D04-C: (a) đăng ký D04-C2 cho
     vùng trượt (input phi Gauss n=4,096 — tăng restart/n; single-index — không kỳ vọng lợi) chỉ khi chủ dự án muốn mở
     rộng claim; (b) không mở rộng sang dữ liệu thật trước khi có cơ chế chống phân kỳ (clip input) đăng ký riêng.
   - Bản D04-C chạy trùng trên e08 (cùng code/seed) đã xong 04:00 UTC: 640/640 unit **bit-identical** với e09 (risk và
     capture) → learner D04 (torch CPU 1 thread) tái lập được giữa các kernel Kaggle (khác với EGC giữa cục bộ↔Kaggle).
2. **D10-D**: cải thiện power (variance-adaptive / predictable-mixture bets), dữ liệu nhóm thật.
3. **Đăng ký mới (không phải Wave 3)**: D03-R — ARD geometry chỉ cho hồi quy, fit length-scale khả mở rộng (nhiều dòng
   subsample hơn / gradient-based), tích hợp vào KernelMemory của EGC; bộ chọn context theo recency cho TFM dưới shift
   thời gian; detector+flush (D06/D11).
4. **Screen còn lại**: D01 (adapter Q/K trong TFM + DiagScale — cần sửa internals TabICL/TabPFN, GPU), D07 (router
   OOF: cần kho OOF ≥ 12 task dev gồm expert GPU; G0-C chỉ lưu dự đoán test theo rep, không đủ OOF). D08 cần Julia
   (wheel/binary offline qua dataset) hoặc thay PySR bằng bộ tìm kiếm Python thuần (đổi protocol). D12 chỉ thăm dò.
5. LimiX-2: tích hợp inference (giấy phép cho phép đánh giá) nếu cần bảng baseline đầy đủ.

## 8. Tài khoản & năng lực
6 tài khoản Kaggle (alias e08–e13; e11 từ 21:51 12-12, e13 từ 00:00 13-12, e12 từ 01:24 13-12). Ước tính ban đầu cần
4 (đỉnh 4 job GPU: D01, D02, D07, D09) + 2 dự phòng. Thực tế nghẽn là hàng đợi RTX phía Kaggle, không phải số tài
khoản. Quy tắc tài nguyên gốc: 2 GPU + 5 CPU mỗi tài khoản; chủ dự án: 1 job GPU/tài khoản cùng lúc.

## 9. Bản đồ file research_v1
- `agent_runbook/` — gói kế hoạch gốc (RESEARCH_MASTER_PLAN, AGENT_EXECUTION_RUNBOOK, ROOT_CAUSE_AUDIT, PRIOR_ART,
  HYPOTHESES, TEST_CASE_MATRIX.json, EXECUTION_PLAN.yaml, EXPERIMENT_REGISTRY.json …).
- `lib/` — `tasks.py` (load/splits theo manifest), `models.py` (NumericPrep, make(...) cho mọi model).
- `ops/` — `kpush.py` (Kaggle), `probe.py`, `pipeline_cpu*.sh` (chuỗi CPU Wave 0).
- `jobs/G0-*` — Wave 0; `jobs/Dxx-S|D/` — protocol.md, sim_*.py, kaggle_*.py, analyse_*.py, *_TABLES.md,
  *_REPORT.md, verdict.json, raw/ (jsonl đã phân tích được commit bằng `-f`; pip_freeze.txt cho chạy Kaggle).
- Dữ liệu dự đoán G0-C (565 npz, 69 MB) ngoài git: `/home/user/rv1_kaggle/g0c_e10_preds.tar.gz` (sha256 trong
  `jobs/G0-C/raw/kaggle_e10/preds_sha256.txt`) + output kernel e10 `ecg-g0c-panel` v2.
- G0-C bản CPU cục bộ (dùng cho kiểm tra khác máy): `jobs/G0-C/raw/panel_cpu/rows.jsonl`, smoke `jobs/G0-C/raw/smoke_local/rows.jsonl`;
  dự đoán (npz) ngoài git ở `/home/user/rv1_kaggle/g0c_local_preds.tar.gz`, sha256 trong `preds_sha256.txt` cạnh rows.
- Log stdout các lần chạy Kaggle/cục bộ: bản sao trong `research_v1/logs/` (cùng cấu trúc thư mục `/home/user/rv1_kaggle/`, gồm cả các lần chạy hỏng ở `failed/`); file npz dự đoán vẫn ngoài git.
- Log cục bộ (trước ở scratchpad): `research_v1/logs/local/` — G0-B null/power/analyse, G0-C smoke + panel CPU, G0-D
  lần tải OpenML (`g0d_fetch_run*.log`), pipeline CPU, D04 real, D05/D06/D11 full; smoke cục bộ trước khi khoá protocol
  (`smoke/d02smoke` — bằng chứng nhiễu prior-shift dẫn tới sửa test-prevalence; `d04smoke` — plateau XOR; d05, d10, d04d);
  kết quả probe Kaggle (`probe/e08|e10/probe.json`: RTX PRO 6000 Blackwell Server Edition, 48 CPU, 176.9 GB RAM,
  Python 3.13, torch 2.11+cu130, không DNS ra ngoài khi internet OFF); probe T4+internet trên e09 không bao giờ chạy;
  script trợ giúp `tools/` (inspect_meta.py, grep_desc.py dùng khi tuyển task G0-D).
- Gói kế hoạch gốc (zip) đã đối chiếu: 19/19 file trùng khớp byte với `research_v1/agent_runbook/`.
- Không đưa lên repo (cố ý): token/tên tài khoản (`secret_scan.sh` chứa tên thật — logic: git grep KGAT_, hf_ token và
  danh sách tên tài khoản, chặn commit nếu khớp); wheel tabpfn 10.3.0 và cache OpenML (`dl.pkl`) — tải lại được.
