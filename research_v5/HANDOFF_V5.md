# HANDOFF V5 — toàn bộ kết quả, giả thuyết, suy luận và hướng tiếp theo (phiên 2026-12-13 → 12-14)

Tài liệu này gom **mọi thông tin hữu ích** của phiên làm việc đã chạy V3 → V4 → V5.1, để một phiên khác đọc,
đánh giá và đề xuất hướng tiếp. Tài liệu chỉ ghi sự thật: kết quả âm được báo đúng như đã chạy. Số liệu được lấy
từ `results/<JOB>/summary*.json`, nên có thể kiểm lại.

Thứ tự đọc:
1. File này.
2. `research_v5/STATUS_V5.md`: bảng verdict từng test. Bảng này được cập nhật khi job chạy xong.
3. `research_v5/results/<JOB>/protocol.md`, `summary.json`, `verdict.json`.
4. Spec gốc: `research_v5/spec/TEST_EXECUTION_SPEC_V5.1.md` và `TEST_CASE_REGISTRY_V5.1.json`.
5. Lịch sử: `research_v3/STATUS_V3.md`, `research_v4/STATUS_V4.md` và `research_v4/PLAN_V4.md`.
6. Báo cáo cuối theo từng track (theo mẫu của spec): `research_v5/FINAL_REPORT_V5.md`. Báo cáo từng job:
   `results/<JOB>/REPORT.md`, sinh bằng `python research_v5/tools/make_reports.py`.
7. Toàn bộ hội thoại phiên này (tin nhắn của chủ dự án và báo cáo của agent, đã che bí mật):
   `docs/chat_archive/SESSION_2026-12-14_V3_V4_V5.md`.
8. Báo cáo thời gian và độ trễ GPU RTX, và đề xuất hướng sau V3: `research_v3/GPU_TIMING_AND_NEXT_DIRECTION.md`.
9. Quyết định của chủ dự án trong phiên: `state/DECISIONS.md` D-022..D-025.
10. Kiểm C0-03 trên mọi unit dữ liệu thật: `results/C0-03-REAL/` (130/130 PASS).
11. Sổ sử dụng task (dùng để chọn task chưa đụng cho W4): `research_v5/DATA_USAGE_LEDGER.json`.
12. Khôi phục dữ liệu: `research_v5/tools/restore_data.py`. california_housing: xem `research_v5/README.md`.
14. **Kiểm đầy đủ tự động:** `python research_v5/tools/audit_handoff.py --transcript <session.jsonl>` sinh `research_v5/AUDIT_CHECKLIST.md`, mỗi mục ghi PASS hoặc FAIL. Lưu trữ chat: `research_v5/tools/export_chat.py`.
13. Red flag của E3: `results/E3-REAL/RED_FLAG_SCREENING.md`. Kết quả âm/dương dạng thẻ: `knowledge/findings/*/ecg_v3_v4_v5.md`.

---

## 0. Bối cảnh: chuỗi nghiên cứu dẫn tới V5

| Phiên bản | Câu hỏi | Kết luận | Bài học mang sang |
|---|---|---|---|
| V3 (PR #1, #2) | EGC: residual chứng nhận trên bộ nhớ ARD; Track A (participant CS); Track B (robust loss) | D3b PASS: an toàn (harmful 0/104), giúp khi có residual (−.089 log so với memory) nhưng **thua LightGBM** (+.049). D4 FAIL: không chuyển sang task mới (3/8 ô). A1 FAIL: hợp lệ nhưng không thêm power (envelope phóng đại E[U²] 9–32×). B3 FAIL: Huber boosting mạnh hơn. | Memory là nút thắt, nên thay bằng base mạnh. Null cần ≥ 400 unit. Gate "any step = 0/104" quá khắt khe (Wilson upper .052 tại 1/104). |
| V3 vận hành | GPU RTX PRO trên Kaggle | Thời gian chờ hàng đợi chiếm khoảng **66%** tổng thời gian job GPU; CPU Kaggle chạy ngay | Ưu tiên CPU (CPU-first); GPU chỉ khi thật cần |
| V4 (PR #3–#5) | CRB: residual chứng nhận trên LightGBM | E0 PASS. **E1 FAIL**: perm any-step 33/400, harmful 32/400, gần hết ở diamonds n=2000. **E2 FAIL**: CRB/base ≈ 1.000, gần như không chứng nhận; giữ V riêng làm CRB kém LGB_full +.066 log. | Nguyên nhân E1: **chứng nhận theo Huber nhưng base và metric là MSE** (lệch loss). Nguyên nhân E2: base mạnh fit trên S∪… để lại rất ít residual; e-process với cận δM lớn thì không đủ power. |
| V5.1 (phiên này) | Gói spec CSRA "Test Execution V5.1": 75 test, 4 track (COMMON/E/P/S), wave W0–W4 | Xem §2–§4 | Xem §5–§6 |

**Yêu cầu của chủ dự án cho V5:** *"Chạy E1b gộp với F1 trong cùng một lượt: dùng loss bình phương và cross-fit"*,
cộng với tất cả test trong zip V5.1.

### 0.1 Đề xuất "E1b + F1" được hiện thực ra sao (quan trọng)

- **Loss bình phương bị spec V5.1 §1.2 cấm làm loss chứng nhận.**
  - Spec cấm `ClippedSquaredLoss.from_targets()` vì cận của nó lấy từ quantile mẫu. Cận không chứng minh được thì
    Z không còn bị chặn và e-process mất tính hợp lệ.
  - Vì vậy "E1b" được làm theo đúng spec: chứng nhận theo **Huber**, với delta tính từ y_S
    (`HuberLoss.from_targets`, δ = 1.345·1.4826·MAD).
  - Trong các thiết kế mô phỏng, δ ≈ 7 trong khi residual ≈ 1. Do đó Huber gần như **bậc hai trên residual**:
    về thực chất đây chính là ý đồ "loss bình phương", nhưng giữ được cận chứng minh được `diff_bound(M) = δM`.
  - RMSE chỉ được báo cáo như metric phụ, **không chứng nhận**.
  - Điểm này đồng thời sửa nguyên nhân FAIL của V4-E1: lệch loss giữa chứng nhận và đánh giá. Ở V5, metric chính
    (T Huber gain) trùng với loss chứng nhận.
- **"F1 cross-fit"** được hiện thực trong `FrozenBaseCRB`:
  - Base F **đóng băng**, fit chỉ trên H.
  - **Toàn bộ residual learner được cross-fit** (3 fold trên S): proposals, chọn đường đi, η, clip H/M.
  - V chỉ dùng để chứng nhận, tại các checkpoint hình học. Mỗi checkpoint dùng mức α/|cps| (Bonferroni).
  - Dự đoán = F(X) + clip(tổng tuần tự các bước, ±M). Dự đoán này trùng bit với dự đoán đã chứng nhận trên V (E0-04).
  - Biến thể "**cross-fit certification**" (dùng cả V theo kiểu cross-fit để chứng nhận) **chưa chạy thành arm
    riêng**, vì spec V5.1 không có test cho nó. Nó có thể thêm thành arm phụ (xem §6).

---

## 1. Hạ tầng V5 (đã build, đã test)

Toàn bộ nằm trong `research_v5/`. Không có thay đổi nào ở `ecl/`, `ecl/_reference/`, `ops/kq.py` hay production
defaults; test C0-01 kiểm điều này so với merge-base origin/main. Loop kq vẫn TẮT.

| Thành phần | File | Ghi chú kỹ thuật |
|---|---|---|
| Seed | `common/core.py` `make_rng(51_000_000, track, test_id, rep, extra)` | sha256 nên độc lập giữa track/test/rep |
| CP chính xác | `cp_upper/cp_lower` | Clopper–Pearson một phía |
| Chuẩn hoá gain | `normalize_gain` | báo lỗi nếu Z < −1 − 1e-10 (cận bị vi phạm) |
| E-process vector hoá | `common/eproc.py` `first_crossing` | cumsum theo λ rồi logsumexp; khớp `ecl/evalue.MixtureBettingEProcess` (E0-10) |
| Split | `common/splits.py` `split_hsvt` | H/S/V/T = .5/.2/.15/.15. Nguyên nhóm vào một phần; timestamp bằng nhau thành một unit; gán theo midpoint mass |
| Khoá giao thức | `common/lock.py` | hash protocol.md, analysis.py, global_config, common/*.py, track_<t>/*.py, experiments/<t>_*.py. `lock()` từ chối nếu đã có raw/full. `require()` chạy trong run.py. **Sửa common/*.py sẽ vô hiệu mọi lock.** |
| Phân tích | `common/analysis.py` | phân tích đăng ký trước cho E1/E2/P1/S1 |
| Track E | `track_e/frozen_base_crb.py`, `track_e/sim.py` | FrozenBaseCRB: fail-closed (`fail_closed:nonfinite_y`, …), kiểm hash base sau fit, `refit()` trả `UncertifiedModel(certified=False)` |
| Track P | `track_p/pareto.py`, `track_p/streams.py` | IUT (global AND mọi group). Luồng global iid tách khỏi luồng group-conditional. Allocator bottleneck dự đoán được, hoà tương đối 1e-9 thì chọn index nhỏ nhất. `prefix_states` cho mô phỏng chính xác |
| Track S | `track_s/ratio_set.py`, `track_s/sim.py` | ratio set CP hữu hạn bin (chép nguyên bản reference), tail δ/(4J). ABSTAIN nếu pL = 0. `check_error_budget` |
| Job | `experiments/{e,p,s}_jobs.py`, `e3_real.py`, `p2_real.py`, `s2_real.py`, `run.py` | |

Cấp chạy: smoke → screening → full. Raw nằm ở `results/<JOB>/raw/<level>/<test_id>.jsonl`.
Commit khoá: `106bc2b` (W0/W1), `ea24612` (W2), `4a87187` (W3).

---

## 2. Kết quả (đã chạy)

### 2.1 W0/W1 — tính đúng: 27/27 PASS (`results/W0-W1/`)

- **C0-01..04:**
  - repo guard;
  - lock toy;
  - split isolation;
  - tái lập.
- **E0-01..14 (19 test pytest):**
  - 0 bước nghĩa là trùng bit với F;
  - đổi y_V không đổi proposals hay đường đi;
  - dự đoán chứng nhận trùng bit;
  - fail-closed;
  - kiểm hash base;
  - e-process vector hoá khớp class, …
- **P0-01..05 (IUT):** P0-05 lần full đầu FAIL vì hoà số thực giữa các nhóm có cùng multiset z. Đã sửa bằng dung
  sai tương đối 1e-9, kiểm 20k seed không lệch. Log FAIL được giữ ở `run1_FAIL_*`.
- **S0-01..07:** chạy lại sau amendment A1.
- **SPEC-REF:** 4 test reference của spec PASS.
- junit cuối: `junit_cps.xml` có 16 passed, chạy trên code cuối. `run2_pre_A1_junit_cps.xml.txt` là bản trước A1.

### 2.2 E1 — hiệu chỉnh null của e-process và CRB end-to-end: **PASS toàn bộ**

| Test | Nội dung | Kết quả full |
|---|---|---|
| E1-01 | null chính, 5000 rep | 112/5000 vượt, CP upper .026 ≤ .06 ✅ |
| E1-02 | | 119/5000, .028 ✅ |
| E1-03 | | 8/5000, .003 ✅ |
| E1-04 | | 82/5000, .020 ✅ |
| E1-05 | | 92/5000, .022 ✅ |
| E1-08 | | 148/5000, .034 ✅ (sát α .05 nhất nhưng vẫn dưới) |
| E1-09 | Bonferroni theo checkpoint | 48/5000, .012 ✅ |
| E1-10 | power theo drift | drift .05: 15.7%, n dừng trung vị 499; drift .1: 66.5%, n dừng trung vị 482 (REPORTED) |
| E1-06 | CRB end-to-end, null hoán vị, n=2000 | 1/1000 chứng nhận sai, CP upper .0047 ✅ |
| E1-07 | CRB với base oracle (không còn residual), Gauss và t3 | 0/1000, CP upper .003–.006 ✅ |

Diễn giải:
- **Lỗi của V4-E1 (33/400 sai) không còn.** Nguyên nhân là lệch loss (Huber vs MSE); V5 chứng nhận và đánh giá
  cùng Huber.
- Cross-fit toàn bộ learner giữ S/V độc lập.
- Ở null thật, CRB bỏ phiếu trắng (abstain) 99.9–100%.

### 2.3 E2 — positive/negative controls: **gate PASS; E2-04 FAIL riêng lẻ**

Kết quả **full** (100 rep độc lập mỗi ô, 4500 unit, 0 lỗi). Mỗi ô ghi tỷ lệ chứng nhận và gain Huber tương đối
trung vị trên T. Số trong ngoặc là kết quả screening.

| Cấu trúc | mod n=500 | mod n=2000 | mod n=5000 | weak n=2000 | weak n=5000 | harmful (mọi ô) |
|---|---|---|---|---|---|---|
| E2-01 const | 7% | **96%**, .156 (97%) | 100%, .179 | 10% | 84%, .055 | 0 |
| E2-02 linear | 1% | **96%**, .158 (93%) | 100%, .176 | 8% | 86%, .056 | 0 |
| E2-03 sin (SHAPE) | 0% | **78%**, .124 (85%) | 100%, .165 | 1% | 78%, .048 | 0 |
| E2-04 XOR-like PAIR | 0% | **25%**, trung vị 0 (22%) → **FAIL** | 78%, .145 | 0% | 67%, .036 | 0 |
| E2-05 offset nhóm nhị phân | 0% | 88%, .155 | 100%, .181 | 3% | 81%, .050 | 0 |
| E2-06 ngoài thư viện (3-way) | 0% | 0% | 40%, trung vị 0 | 0% | 36% | **0** (CP upper .0295) |
| E2-07 không residual | 0% | 0% | 44%, trung vị 0 | – | – | **0** (CP upper .0295) |
| E2-08 ngoại suy support | 30% | **100%, .629** | 100%, .652 | – | – | 0 |
| E2-09 SNR thấp (n = 200/500/1000) | 0% | 0% | 0% | – | – | 0 |

- **Gate E2 (full):**
  - 3/4 cấu trúc lõi qua (E2-01/02/03); median của các gain tương đối là .156 ≥ .05.
  - E2-06 và E2-07: harmful 0/100, CP upper .0295 ≤ .06.
  - Gate PASS, nên được phép chạy E3.
- **E2-04 FAIL riêng lẻ** (gain trung vị 0 ở n = 2000). Registry ghi E2-04 là phụ thuộc của E3; chi tiết ở §3.
- **Tổng harmful:** 0/4500 unit.

- **Phát hiện 1 — ngưỡng cỡ mẫu.** Ở n_update = 500, gần như không chứng nhận gì, dù bản không chứng nhận
  (`CRB_uncert`) đã tìm được gain .10–.13. Chi phí của chứng nhận là **mất power ở n nhỏ**, vì cận δM lớn so với
  gain mỗi điểm.
- **Phát hiện 2 — PAIR.** Tương tác cặp kiểu XOR khó: ở n = 2000 chỉ 25% chứng nhận (full). Mỗi fold chỉ có khoảng 2/3·S
  điểm để tìm đúng cặp trong top-6 feature. Spec có thể đã ước lượng quá lạc quan.
- **Phát hiện 3 — E2-07 ở n = 5000.** Có 44% chứng nhận ở full (57% ở screening, gain trung vị .022) dù residual "thật" = 0. Đây **không phải
  lỗi**: base LightGBM fit trên H vẫn có bias/variance mà CRB sửa được. Không có chứng nhận nào gây hại.
- **Phát hiện 4 — ngoại suy (E2-08).** Khi H thiếu support (x3 ≤ .6), CRB sửa F với gain khoảng 63%. Đây là
  use-case thực dụng mạnh nhất của track E.

### 2.4 P1 — Pareto-safe (IUT global + mọi nhóm) mô phỏng: **gate PASS**

- **Null.** Tỷ lệ false-safe lớn nhất là P1-06 K10 balanced (worst group −.02, sát biên): 51/2000, CP upper .032 ≤ .06.
  - P1-02/03/04/05: ≤ 14/2000.
  - P1-07 null phương sai thấp ở biên: 0/2000.
  - P1-10 overlap null: 43/2000 (REPORTED).
- **Power.** P1-01 ≥ .9975 ở mọi K; P1-07 alt_hetvar 100%; P1-09 có nhóm hiếm .5%: .999.
- **Chi phí nhãn (median tổng nhãn), so adaptive với uniform với active round-robin:**

| Thiết kế | adaptive | uniform | active RR |
|---|---|---|---|
| P1-01 K10 | 3662 | 7128 | 3663 |
| P1-08 K10 alt_hetmean | 2301 | 8645 | 2437 |
| P1-08 K10 one_harmed (null) | 2008 | 15254 | 2830 |
| P1-08 K5 alt_hetmean | 1486 | 3931 | 1486 |
| P1-08 K2 alt_hetmean | 1028 | 1739 | 1028 |

- **Suy luận quan trọng (âm một phần):**
  - Adaptive tiết kiệm 41–72% nhãn so với uniform. Phần lớn khoản lợi đến từ việc **ngừng lấy mẫu nhóm đã vượt
    ngưỡng**: active round-robin cũng làm điều đó.
  - So với active RR, adaptive **gần như không tiết kiệm khi H1 đúng** (0–6%). Nó chỉ tiết kiệm khi có nhóm
    bị hại (fail-fast: 15–29% ở P1-08 one_harmed, tới khoảng 68% ở một số null khác).
  - Tỷ lệ chấp nhận giống hệt nhau giữa các policy, vì dùng cùng prefix luồng.
  - Claim "bottleneck allocation" nên viết lại thành *"dừng nhóm đã chứng nhận + ưu tiên nhóm yếu nhất để fail-fast"*,
    không phải tăng power.

### 2.5 S1 — chứng nhận robust với covariate shift (ratio set hữu hạn bin): **gate PASS (có amendment A1)**

- **Coverage của ratio set thật.**
  - CP lower ≥ .9979 ở mọi thiết kế thường.
  - S1-10 (bin hiếm, p = 5e-5): 60% abstain đúng luật (pL = 0); phần không abstain có coverage .977–.988.
- **False-cert robust.** ≤ 13/5000 ở mọi null (S1-01..04, 06), CP upper ≤ .0041.
- **Unweighted bị đánh bại rõ rệt dưới shift.**
  - Null r2: 4813/5000 chứng nhận sai.
  - Null r5/r10: 5000/5000 sai.
  - **Đây là bằng chứng mạnh nhất cho track S:** bỏ qua shift thì gần như luôn chứng nhận sai.
- **Plug-in và oracle** có false-cert khoảng 1.5–3% ở null (dưới α).
  - Riêng S1-08 (shift trong bin) và S1-09 (concept drift .2): plug-in và oracle chứng nhận sai **86–89%**; robust chỉ
    sai 25/1000 ở J2 và 1/1000 ở J4.
  - Đây là lúc giả định bị vi phạm. Robust không được đảm bảo, nhưng hỏng ít hơn nhiều.
- **Power (âm một phần).**
  - Với D hai điểm ±1 (thiết kế đăng ký gốc), power robust gần 0 khi J ≥ 4: r2 J4 alt .1 chỉ 46/5000; r5 J4 17/5000.
    Với J2 thì r2 .50, r5 .13.
  - Nguyên nhân: envelope theo từng điểm, D_lower = wL·D nếu D ≥ 0 và wU·D nếu D < 0, phạt theo E|D|. Khi |D| luôn
    bằng 1 thì phạt cực đại.
  - **Amendment A1** (thêm sau screening, trước full; không bỏ hay sửa thiết kế nào) bổ sung thiết kế nhiễu thấp
    D = m + s·Rademacher. Ở đó power robust là 92–100% với r2/r5 và J2/4/8.
  - Gate đạt nhờ các thiết kế A1. **Người đánh giá cần biết rõ: power ở thiết kế gốc gần 0.**
- **Hướng sửa có cơ sở.** Dùng envelope theo **bin**, không theo từng điểm: inf_w Σ_b w_b·mean_b(D), một LP trên ratio
  set. Envelope này phạt theo |mean_b D| thay vì E|D|, nên power sẽ cao hơn nhiều. Chưa làm (§6).

### 2.6 W3 — dữ liệu thật (chỉ dev task)

- **E3-REAL** (8 task dev): **red flag ở screening → dừng, không chạy full** (`results/E3-REAL/RED_FLAG_SCREENING.md`).
  - Arms: F_frozen, CRB_cert, CRB_uncert, LGB_retrain_HS, LGB_retrain_HSV, LGB_tuned_HS.
  - **Red flag:** bike_sharing (temporal), n = 2000. Chứng nhận 5/5 seed nhưng gain Huber trên T là −1.39…−1.59 (RMSE
    126 → 200).
  - **Chẩn đoán:** split temporal H → S → V → T. S chỉ có hè, V chỉ có thu, T chủ yếu mùa đông. Patch theo
    season/month ngoại suy sai sang mùa đông.
    - Chứng nhận chỉ đúng cho phân phối V; T không cùng phân phối với V nên giả định bị vi phạm. Đây không phải lỗi
      e-process.
    - Đây là **giới hạn thực dụng nghiêm trọng**: an toàn được chứng nhận không chuyển qua được dịch chuyển thời gian.
  - **Phần còn lại của screening:**
    - CRB_cert dương ở bike (n = 500: .52; n = 5000: .68), wind (n = 2000: .16), qsar (n = 2000: .04).
    - california, diamonds, employee, house: luôn abstain (gain 0).
    - LGB_retrain_HSV thường tốt hơn CRB_cert, nên **không có lợi thế thực dụng** theo spec §9.
  - **Ô bỏ qua** vì n_update > pool: moneyball mọi n, employee/qsar/wind 5000, house 2000/5000. Không có unit lỗi.
  - **Lượt full** tự khởi động sau screening và bị dừng sau 28 unit. Raw giữ ở `raw/full_ABORTED_screening_redflag/`,
    không phân tích.
  - Registry ghi E2-04 (FAIL) là phụ thuộc của E3; gate E2 tổng (3/4) cho phép chạy.
- **P2-REAL** (5 task có nhóm định nghĩa từ covariate):
  - Screening: **25/25 ABSTAIN_INSUFFICIENT_EVIDENCE**, false-safe 0.
  - Nguyên nhân 1: nhóm nhỏ (< m0 = 20 dòng ở nửa group của V; bike: spring/winter; house_prices: 4 nhóm hiếm).
  - Nguyên nhân 2: gain thật trên dữ liệu thật rất nhỏ so với cận δM (California .6%, diamonds .4%, employee .3%),
    nên với γ0 = 0 và ε = .01 không đủ nhãn để vượt.
  - Bike có gain global +56% (patch rất có ích) nhưng vẫn abstain vì nhóm thiếu.
  - Đây là hành vi đúng (an toàn) nhưng **không có power trên dữ liệu thật ở cỡ V hiện tại**.
- **S2-REAL** (4 cặp source/target):
  - Screening: **12/12 NOT_CERTIFIED**. Coverage 6/6 trên các cặp mà giả định đúng do xây dựng.
  - W_max: 1.3 (bike), 1.5 (wind), 5.0 (diamonds), 5.9 (california).
  - Gain target thật: −.8% (bike), +1.7% (wind), +.3%, +2%.
  - Unweighted và plug-in cũng không chứng nhận: gain quá nhỏ so với δM.
  - Riêng bike_year: gain trên V nguồn +1.6% nhưng target −.8%. Đây là ví dụ thật về patch tốt ở nguồn mà hại ở
    đích (concept drift theo năm), và cả robust lẫn unweighted đều **không** chứng nhận nó.
- **Full (10 seed):**
  - P2: **50/50 ABSTAIN**, false-safe 0. Gain T global trung vị: bike +56%, employee +1.2%, house +1.2%, california
    +.6%, diamonds +.4%.
  - S2: robust **0/40** chứng nhận, coverage 20/20 trên các cặp giả định đúng.
    - Unweighted chứng nhận 1/10 ở bike_year và 1/10 ở diamonds_carat; cả hai không gây hại trên T.
    - Gain target trung vị: wind −1.4%, bike −.3%, diamonds +.7%, california +1.2%.
  - Kết luận: an toàn nhưng **không có power trên dữ liệu thật**. Đây là điều §5.2 dự đoán.
- Kết quả E3: dừng ở screening do red flag (xem mục E3 ở trên).

### 2.7 W4 (E4-01, P3-01, S3-01) — **KHÔNG chạy**

Spec yêu cầu giao thức xác nhận mới được khoá và dùng task chưa từng đụng tới. Wave này cần chủ dự án duyệt danh sách
task và ngân sách, nên không được tự chạy trong phiên này.

---

## 3. Sai lệch so với spec và quyết định trong phiên (đều đã ghi trong protocol)

1. **P0-05 tie-break:** thêm dung sai tương đối 1e-9 khi hoà, chọn index nhỏ nhất. Lần chạy FAIL được giữ lại.
2. **P1 null labelling:** dung sai 1e-12 khi xác định thiết kế nào là null (tránh tổng số thực sai ở biên). Đã khoá
   lại P1 trước khi chạy full.
3. **S1 amendment A1:** thêm thiết kế nhiễu thấp, đánh giá gate trên mọi alternative. Ghi trong protocol trước full.
4. **P2:** γ0 = 0, ε = .01 (khác γ0 = .05 của mô phỏng). Lý do: gain thật quá nhỏ so với δM; ghi trong protocol trước
   khi chạy.
5. **E3 MAX_SHAPE:** khi d > 20, SHAPE giới hạn ở top-20 feature theo gain của F.
6. **california_housing:** tải từ OpenML 44977 (Public), sha256 6a7707ea…c0. File nằm ngoài repo, ở
   `/home/user/rv1_data/v5/`.
7. **S2 cặp tự nhiên** (bike_year, wind_decade): giả định covariate shift **đáng ngờ**. Hai cặp này chỉ dùng để
   minh hoạ hoặc stress, không phải bằng chứng.
8. P2/S2 không gọi `check_isolation` ngay trong unit (E3 có gọi). Đã kiểm bù sau khi chạy: `results/C0-03-REAL/`, 130/130 PASS.
9. Dòng raw thiếu `protocol_hash`/`code_sha` trên từng dòng (schema §7.2). Hai giá trị này nằm ở `LOCK.json`/`protocol.sha256` và `_runs.log` (code_sha = HEAD lúc lượt chạy kết thúc). Kích thước mô hình không được ghi.
10. P2/S2 smoke chạy sau `lock()` nhưng trước commit khoá `4a87187`; hash đã được ghi trước khi đọc kết quả.
11. Spec yêu cầu có metric "robust lower-gain width" (track S) và "minimum group sample size" (track P, tách riêng), nhưng hai metric này chưa được tính.
12. Lock của E3/P2/S2 phủ `experiments/<t>_*.py`, nhưng **không** phủ `e3_real.py` (với P2/S2) hay `track_e/`. Commit
   `4a87187` mới là khoá thật của toàn bộ code.

---

13. **Baseline của spec chưa chạy:**
    - Arm E3 (spec §4.4, mục 7–9): `ScoreStop`, `LTT/aLTT`, `RP test`. Spec chỉ đòi chúng "nếu có implementation hợp lệ";
      repo chưa có nên chưa chạy (ghi trong docstring `e3_real.py`).
    - Comparator S1/S2: `Weighted LTT`, cũng chưa chạy.
    - Amendment A1 của V4-R0-PRIOR coi SCST (kiểu ScoreStop) là baseline **bắt buộc** cho E3. Yêu cầu này chưa được
      thực hiện và là việc cần làm nếu muốn claim novelty so với ScoreStop.
14. **E3b cố ý lệch khỏi spec §4.4.** Spec quy định task theo thời gian phải "earlier H, then S, then V, then latest T".
    E3b đặt V và T cùng giai đoạn (gán khối ngẫu nhiên) để sửa red flag của E3. Chủ dự án đã quyết định (D-026). Đổi
    lại, E3b không còn đo "dự báo tương lai" như spec gốc.
15. **Lỗi vận hành ở E3:** chuỗi lệnh nền tự chạy full ngay sau screening mà chưa kiểm red flag. Tôi phát hiện và dừng
    sau 28 unit; raw giữ ở `raw/full_ABORTED_screening_redflag/`. Với E3b, full chỉ chạy khi chủ dự án đồng ý sau khi
    xem screening.
16. **Raw được commit dù có pathspec loại trừ.** Lệnh `git add research_v5 ':!research_v5/results/*/raw'` ở commit
    `4a87187` không loại được raw. Raw vẫn nằm trong repo (file lớn nhất 44 MB, tổng khoảng 320 MB); không ảnh hưởng
    kết quả.

## 4. Giả thuyết: trạng thái hiện tại

| ID | Giả thuyết | Trạng thái |
|---|---|---|
| H-E1 | e-process mixture-betting hợp lệ (≤ α) với Z bị chặn chứng minh được | **Ủng hộ** (E1-01..09, 35k rep) |
| H-E2 | FrozenBaseCRB (F đóng băng + cross-fit toàn learner) không gây hại ở null | **Ủng hộ** (E1-06/07: ≤ 1/1000; E2 harmful 0) |
| H-E3 | CRB nhặt được cấu trúc base bỏ sót: const/linear/shape/offset/ngoại suy | **Ủng hộ** từ n ≥ 2000. **Bác bỏ** ở n = 500 (power ≈ 0) |
| H-E4 | Tương tác cặp (PAIR) | **Bác bỏ ở n = 2000** (E2-04 FAIL: 25%); ủng hộ ở n = 5000 (78%) |
| H-E5 | Trên dữ liệu thật CRB_cert thắng F và không thua retrain | **Bác bỏ** (E3b full FAIL: 3/8 dương, retrain ≥ CRB ở 6/8). Ngoại lệ: task temporal (bike, wind) CRB thắng retrain. Trước đó: (E3 screening: chủ yếu abstain; retrain_HSV tốt hơn). **Bác bỏ cho regime temporal**: chứng nhận 5/5 nhưng hại −154% trên bike n = 2000 |
| H-E6 | Chứng nhận trên V bảo vệ được T khi T dịch chuyển theo thời gian (khác support) | **Bác bỏ** (E3 red flag: chứng nhận 5/5 nhưng gain T −154%). E3b kiểm phiên bản có V cùng giai đoạn với T |
| H-E7 | Khi V cùng phân phối với T, chứng nhận chặn được patch có hại trên dữ liệu thật | **Ủng hộ** (E3b full: 0/66 gây hại, CP upper .044; screening: 0/19 chứng nhận gây hại; bike n = 2000 và house_prices bỏ phiếu trắng dù CRB_uncert hại −.15…−.64) |
| H-P1 | IUT global + group-conditional hợp lệ (false-safe ≤ α) | **Ủng hộ** (max .032 CP upper) |
| H-P2 | Allocation bottleneck tiết kiệm nhãn | **Ủng hộ so với uniform. Không ủng hộ so với active RR khi H1 đúng** |
| H-P3 | Pareto-safe khả thi trên dữ liệu thật | **Chưa ủng hộ** (screening 0% accept; nhóm nhỏ và gain nhỏ) |
| H-S1 | Ratio set hữu hạn bin phủ w thật và robust không chứng nhận sai | **Ủng hộ** |
| H-S2 | Robust có power hữu dụng | **Chỉ khi D ít nhiễu**. Envelope từng điểm là nút thắt |
| H-S3 | Bỏ qua shift (unweighted) gây chứng nhận sai | **Ủng hộ mạnh** (96–100% sai ở null có shift) |

---

## 5. Suy luận xuyên suốt (cho người đánh giá)

1. **Phần lý thuyết và tính đúng là vững.** Mọi null đều được kiểm soát với hàng chục nghìn rep. Đóng góp chắc chắn
   là một *khung chứng nhận đúng* (Huber bị chặn, cross-fit, IUT, ratio set), không phải một mô hình mạnh hơn.
2. **Nút thắt chung của cả 3 track là power trên dữ liệu thật.** Gain thực tế của patch so với LightGBM chỉ khoảng
   0.3–2% loss, trong khi cận chuẩn hoá B = δM ≫ gain mỗi điểm. E-process cần cỡ (B/gain)² nhãn, nên không vượt
   được. Đây chính là bài học của V4-E2, nay thấy lại ở P2/S2.
3. Vì vậy các hướng có triển vọng là **giảm B (cận chặt hơn)** hoặc **tìm nơi gain lớn**:
   - Ngoại suy/support shift: E2-08 có gain khoảng 63%, bike có gain global +56%.
   - Hướng giảm B: cận phương sai thực nghiệm (empirical-Bernstein betting), clip M chặt hơn, Z chuẩn hoá theo
     |patch| cục bộ.
4. **Track S:** unweighted sai gần như chắc chắn dưới shift. Robust an toàn nhưng envelope từng điểm làm mất power,
   nên **envelope theo bin (LP)** là cải tiến rõ ràng nhất có thể kiểm được ngay bằng mô phỏng S1.
5. **Phạm vi của chứng nhận là phân phối của V** (E3 red flag). Khi T dịch chuyển theo thời gian hoặc nằm ngoài support của V, chứng nhận "an toàn" có thể sai rất nặng (−154%). Mọi claim thực dụng phải đi kèm điều kiện V và T cùng phân phối, hoặc có cơ chế bảo vệ support.
6. **Track P:** đóng góp thực là *tính hợp lệ của IUT với luồng tách* cộng *fail-fast*, không phải tiết kiệm nhãn so
   với baseline thông minh. Trên dữ liệu thật cần nhóm đủ lớn hoặc gộp nhóm nhỏ (đăng ký trước).

---

## 6. Hướng phát triển và việc tiếp theo (xếp theo ưu tiên)

1. **E3b FULL ĐÃ CHẠY: E3b-01 FAIL; an toàn PASS** (`results/E3b-REAL/FULL_RESULT.md`, amendment A1 ở commit `1c46246`).
   - **Gate:** median 0; 3/8 task dương; retrain_HS ≥ CRB ở 6/8, nên không có lợi thế thực dụng.
   - **An toàn:** 66 unit được chứng nhận, 0 gây hại (CP upper .044).
   - **Claim hẹp còn đứng:** trên task temporal với V cùng giai đoạn với T, CRB thắng retrain cùng số nhãn
     (bike .72 so với .004; wind .19 so với .14).
   - **Việc tiếp đề xuất:** W4 xác nhận claim hẹp "dịch chuyển mức theo thời gian" trên task temporal chưa dùng, có giao
     thức mới. Hoặc chuyển trọng tâm sang ScoreStop/SCST và các baseline còn thiếu.
   Lịch sử E3b screening (`results/E3b-REAL/SCREENING_RESULT.md`):
   - **An toàn dương:** không red flag; 0/19 chứng nhận gây hại; ô gây red flag ở E3 nay bỏ phiếu trắng.
   - **Thực dụng âm:** chỉ dương ở bike/wind; ở iid/grouped luôn bỏ phiếu trắng, retrain tốt hơn; dự báo gate FAIL.
   - **Lỗi size "full"** (làm tròn nS vượt S-pool) bỏ moneyball, bike, qsar; cần amendment A1 trước khi chạy full.
   - **Việc tiếp:** chủ dự án quyết định có sửa A1 và chạy full không.
   Giao thức gốc: **E3b-REAL** (`results/E3b-REAL/protocol.md`, commit `c4f9094`). V cùng giai đoạn với T bằng cách gán khối ngẫu nhiên trong giai đoạn triển khai; có luật red flag đăng ký trước; smoke OK. Việc tiếp: chạy screening → full. Các phương án đã cân nhắc lúc đầu:
   - (a) V phải cùng giai đoạn hoặc cùng support với T, hoặc tách temporal thành stress test;
   - (b) **chứng nhận có bảo vệ support**: chỉ áp patch khi x nằm trong vùng covariate có trong V, ngoài vùng đó trả về F;
   - (c) seed mới, khoá trước, rồi chạy screening → full.
   Đây là ưu tiên số 1 vì liên quan trực tiếp tới an toàn.
2. **S-bin-LP (mới, rẻ, kiểm được bằng mô phỏng):**
   - Thay D_lower từng điểm bằng cận dưới theo bin: min_{w ∈ ratio set} Σ_b w_b·p̂_b·mean_b(D), có hiệu chỉnh
     anytime-valid. Một cách là chạy e-process riêng cho mean_b(D) trong từng bin rồi kết hợp bằng LP trên các cận
     dưới theo bin.
   - Khoá giao thức mới và chạy lại các thiết kế S1 gốc (±1). Kỳ vọng power > 50% ở r2/r5 với J4.
3. **E-Bernstein (giảm B):**
   - Thay mixture-betting với cận cứng δM bằng betting dựa trên phương sai thực nghiệm (predictable plug-in), vẫn
     hợp lệ vì cận cứng giữ nguyên.
   - Mục tiêu: hạ ngưỡng n từ 2000 xuống khoảng 500 (E2 n = 500 hiện cho 0–3%).
4. **Arm "cross-fit certification" (F1 đầy đủ):** dùng V theo kiểu cross-fit (V1 chứng nhận patch học trên S∪V2 và
   ngược lại), kết hợp e-value bằng trung bình. Có thể tăng hiệu quả dữ liệu; cần test null mới (kiểu E1-06).
5. **P2 với nhóm gộp:** đăng ký trước luật gộp nhóm hiếm (< 5% V) vào "other", dùng ε tương đối theo δM. Chạy lại
   trên dev.
6. **Track E thực dụng = ngoại suy:** chọn task thật có support shift giữa H và vùng triển khai (theo thời gian hoặc
   địa lý). Đó là nơi gain lớn (E2-08) và chứng nhận có giá trị.
7. **W4 (E4/P3/S3) xác nhận:** chỉ làm khi E3 PASS (track E), hoặc sau khi sửa power (P/S). Cần chủ dự án chọn task
   chưa đụng (V4-R0-DATA đã có danh sách: mercedes_benz, allstate_claims, superconductivity, physiochemical_protein,
   …) và khoá giao thức.
8. **Novelty/prior art (từ V4-R0-PRIOR):** novelty thấp–vừa. Gần nhất là ScoreStop (tiệm cận) cùng các công trình
   anytime-valid A/B/model monitoring. Claim nên đóng khung là *"lớp chứng nhận an toàn, có kiểm định null quy mô lớn,
   cho cập nhật mô hình bảng"*.

---

## 7. Vận hành và tái lập

**Bài học vận hành của phiên (để không lặp lại):**
1. Không nối full ngay sau screening trong cùng một chuỗi lệnh nền; phải kiểm red flag và gate trước (lỗi ở E3).
2. Sửa `common/*.py` sau khi khoá sẽ vô hiệu mọi lock (kể cả `lock.py`). Đã phải revert một lần.
3. Monitor nền dạng `until …; sleep` có giới hạn thời gian; job vẫn chạy nếu monitor bị dừng. Chỉ dừng monitor,
   không dừng job.
4. `code_sha` trong `_runs.log` là HEAD lúc lượt chạy kết thúc, không phải lúc bắt đầu.
5. Hoà số thực giữa các nhóm cần tie-break có dung sai (P0-05); gán nhãn null trong mô phỏng cần dung sai (P1).
6. Pathspec loại trừ `':!…/raw'` không chặn được raw (xem §3 mục 16).
7. Hook dừng phiên đòi commit mọi thay đổi, kể cả raw của job đang chạy, nên sẽ có nhiều commit "partial raw".
8. Rà soát thiếu sót phải chạy bằng script cố định (`research_v5/tools/audit_handoff.py`), không dựa vào trí nhớ.

- **Chạy local** (4 vCPU): `python -m research_v5.experiments.run <JOB> <level> <workers>`, rồi
  `python research_v5/results/<JOB>/analysis.py <level>`.
- **Thời gian thực tế (4 vCPU):**
  - E1-DIRECT full vài phút.
  - P1 full khoảng 20 phút.
  - S1 full khoảng 35 phút (210k dòng).
  - E2 full khoảng 2–3 giờ (4500 unit, 2–5 giây/unit/worker).
  - P2/S2 unit 1–5 giây.
  - Kaggle **không dùng** trong V5 (mọi thứ chạy local).
- **Kích thước raw:** S1 165 MB, P1 117 MB (file lớn nhất 44 MB, dưới giới hạn GitHub).
- **Không sửa `common/*.py` sau khi khoá**, vì mọi lock sẽ vô hiệu. Đã từng phải revert một sửa đổi ở lock.py vì lý do
  này.
- **Bảo mật:** chỉ dùng alias; token Kaggle chỉ nằm ở scratchpad/secrets. Grep `KGAT_` trước mỗi commit.
