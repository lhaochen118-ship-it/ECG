# HANDOFF — ECG / EGC v2.0 (Evidence-Gated Consolidation) — tài liệu chuyển giao đầy đủ

Ngày: 2026-12-12. Trạng thái: **mọi job đã chạy xong; G2 và G3 FAIL ⇒ không công bố (D-014); orchestrator đã dừng.**
Hướng tiếp theo được đề xuất: (b) bộ nhớ mạnh hơn — `docs/DIRECTION_B_STRONGER_MEMORY.md`.
Nguồn sự thật: `results/<job>/status.json` (gate), `state/DECISIONS.md` (D-001…D-017), `state/STATE.md`, `docs/plan/`
(kế hoạch gốc, giả thuyết H01–H24, ý tưởng I01–I50, backlog D16–D29). Số trong tài liệu này chép từ các file đó.

---------------------------------------------------------------------------------------------------------------------

## 0. Đọc nhanh (5 dòng)
1. Cơ chế chứng nhận **hợp lệ** (G0 PASS, G1a PASS: 0/600 hợp nhất sai; null/redund 0/…), trừ dữ liệu có **bản ghi trùng**
   (J3.1: 0.175 > 0.096).
2. Trên dữ liệu thật, **EGC không bao giờ làm tệ hơn bộ nhớ của chính nó** (J1.5 6/6, J2.6 6/6; thăm dò 1/30 và 0/22) và
   thường tốt hơn (13/30, 11/22) — nhưng **thua TFM** (TabICL v2) rõ ràng: kernel EGC kém có ý nghĩa 17/20 (dev), 9/10 (holdout).
3. J3.4: 26/26 thất bại nhánh kernel do **chất lượng bộ nhớ kernel**; nhánh TFM: phần dư TFM gần như không học được ⇒ 0 bước.
4. Các tuyên bố cơ chế (Go-CLS đơn điệu, cực đại ở n vừa, cổng mới lạ, β, khôi phục cấu trúc, độ dốc độc lập d) **không
   được ủng hộ**; J3.7: **0/7 tuyên bố Mục 29**. Được ủng hộ: H01, H02/H03 (i.i.d.), H11, H14, H18, H20, H22, H23.
5. Tái lập (J3.3): 2 job cùng phiên bản khớp (J3.2 72/72, J2.1 70/72), 8 job có version gap; 21/21 bảng dựng lại giống hệt.

---------------------------------------------------------------------------------------------------------------------

## 1. Phương pháp (tóm tắt đủ để tiếp tục)
- **Hệ kép**: dự đoán u(x) = G(x) + s(x)·F(x; X_ctx, y − G). F = bộ nhớ nhanh (kernel ridge RBF trên z-score, γ median,
  λ LOO dạng đóng; hoặc TFM in-context: TabICL v2). G = hệ chậm, cộng các khối {CONST, LIN, SHAPE, PAIR} với bước η.
  s(x) = độ quen (cổng mới lạ; tắt mặc định từ D-004).
- **Hợp nhất có cổng bằng chứng**: tách S/V trước mọi thứ (I1). Đề xuất khối (xếp hạng β pha trộn gain hệ kép và gain tự
  thân, η, đường OOF) chỉ dùng S với cross-fit trung thực. Chứng nhận trên V bằng e-process mixture-betting, Bonferroni α/|C|,
  clip H (khối) và M (loss). Δ = h − W h (memory tuyến tính) ⇒ phần h mà memory đã biết không tạo bằng chứng (Mệnh đề 10).
  Tham chiếu = memory-only u⁰_V = f0 + W_VS (y_S − f0). Refit: phát lại cấu trúc đã chứng nhận trên S∪V (không chứng nhận).
- **Phân loại** (§15.8, D-010): hệ kép trên logit, memory = kernel ridge trên phần dư Newton đã chặn ±4; loss log-loss chặn.
- **EGC-TFM** (D-007): đề xuất bằng kernel thay thế, chứng nhận/dự đoán bằng TFM; cột telescoping (~log2 T + 4 lần gọi).
  Nhị phân (D-012): TFM *hồi quy* trên phần dư w ⇒ hệ 0 bước KHÔNG phải bộ phân loại TabICL gốc (hạn chế đã ghi).
- **EGC-TFMc** (D-016, `ecl/egc_tfm_clf_offset.py`): memory = logit bộ phân loại TabICL gốc, cố định (W = 0, Δ = ηh),
  offset cross-fit lồng nhau không rò rỉ; 0 bước ⇒ refit = TFM gốc (test).
- **Invariant I1–I6** (CLAUDE.md): S/V tách trước; đề xuất/bộ nhớ không đọc y_V; tham chiếu = memory-only; clip H, M;
  Bonferroni; mặc định chỉ đổi qua J1.4/J1.6/J2.2 và ghi DECISIONS. Mặc định hiện tại: `configs/egc_default.json`,
  defaults_hash **f3ea541fbf42** (novelty_gate=false, β = 0.5).

## 2. Kết quả toàn bộ (gate + job)

| Gate | Job | Kết quả | Số chính |
|---|---|---|---|
| G0 | J1.1 | **PASS** | 6 bộ sinh null, tỉ lệ bác bỏ 0.000–0.022 ≤ 0.0646 (α + 3SE, 2000 lần); power 0.9945 |
| G1a | J1.2 | **PASS** | null n500/n2000 0/200, redund n500/n2000 0/100; 0 bước trung bình; chạy lại với D-004 vẫn PASS (`results/confirm/J1.2_D004`) |
| G1b | J1.3 | **FAIL** | số bước σ 0.5/1/4 = 14.4/17.6/0 (không đơn điệu); EGC ≤ EGC-path ở σ = 4 ✓ (1.658 vs 1.882) |
| — | J1.4 | NOT_SUPPORTED | familiarity=True: ngoại suy +2.1 % (shift .25), +2.9 % (.5), trong vùng −0.7 % ⇒ novelty_gate=false (D-004) |
| G1c | J1.5 | **FAIL** (vế HGB) | EGC ≥ memory 6/6; ≤ 1.1×HGB chỉ 3/6 (airfoil 1.22, concrete 1.19, energy 1.26) |
| — | J1.6 | MIXED | β = 0.5: trong vùng 0.611 vs 0.618 (tốt hơn), ngoại suy 0.773/1.035 vs 0.742/1.009 (kém) ⇒ giữ β = 0.5 (D-005) |
| — | J1.7 | SUPPORT | lesion σ = 0.5: 1.56 → 0.18 → 0.06 (k = 0, T/2, T); σ = 4: phẳng 0.55 |
| G1d | J2.0 | **FAIL** | chi phí EGC-TFM/TFM 8.3–43.5× (> 10 ở 5/7 ô); diff california 1.30 tuyệt đối (~3e-5 tương đối); 0 bước mọi ô |
| — | J2.2 | SUPPORT (H14) | không biến thể nào thắng mặc định có ý nghĩa (Holm); chi tiết §3.4 |
| — | J2.3 | FAIL | SYN-MIX cực đại gain ở n = 1000 ✓; SYN-ADD gain tăng tới n = 5000 ✗; EGC dốc hơn memory cả hai ✓ |
| — | J2.4 | NOT_SUPPORTED (H09) | ood_gap EGC < memory 2/4 (cần ≥ 3/4; ≤ 1/4 mới bác bỏ); lesion gap nhỏ hơn 3/4 (H15) |
| — | J2.6 | SUPPORT (H18) | log-loss EGC ≥ memory 6/6; tốt rõ banknote (0.031 vs 0.131), spambase (0.151 vs 0.243) |
| — | J2.7 | FAIL (H19) | precision thành phần 0.40 (n1000) / 0.29 (n5000) < 0.7; theo feature 0.89/0.82; Jaccard ổn định 0.18 |
| — | J2.8 | SUPPORT (H20) | n = 20 000: kernel EGC 1 517 s (19 GB), EGC-TFM 76 s, TFM 1.5 s, HGB 0.6 s — đều < 30 phút |
| G2 | J2.1 | **FAIL** | chính = kernel EGC (D-013): kém TFM có ý nghĩa 17/20, tốt hơn 0/20; phụ EGC-TFM: kém 9/20, tốt 1/20 |
| G3 | J3.1 | **FAIL** | duplicates 0.175 > 0.096 (29.4 bước TB, 93.5 % lần chạy có chứng nhận); heavy_tail 0, grouped 0 |
| G3 | J3.2 | **FAIL** | holdout: kernel EGC kém TFM 9/10, tốt 0; EGC-TFM kém 8/10, tốt 0 |
| G3 | J3.5 | **FAIL** | độ dốc EGC đổi theo d +0.13 (CI 0.08–0.19), nhỏ hơn memory +0.18 |
| G3 | J3.3 | **FAIL** | A: J3.2 72/72, J2.1 70/72, 8 job version gap; B: 21/21 bảng giống hệt |
| — | J3.4 | INCOMPLETE (40/43) | kernel 26/26 MEM-KERNEL; TFM nhị phân 14 MEM-LOGIT; 3 ca không quy được |
| — | J2.1c | FAIL (luật) | EGC-TFMc ≈ TFM: 121/123 unit 0 bước, |rel| ≤ 3e-8 (credit_card 2.7e-4); "có ý nghĩa" trên sai số số |
| — | J2.8x | INFO | n = 50 000: EGC-TFM 591 s ✓, kernel EGC 3 310 s/119 GB ✗, memory-only 2 191 s ✗; n = 100 000: EGC-TFM > 1 h ✗ |
| — | J3.7 | 0/7 | xem §5 |
| — | J2.5 (LLM, H16/H17), J3.6 | không chạy | J2.5 mặc định bỏ (cần API LLM; PLAN_7H §6 mục 4, chủ dự án không bật); J3.6 huỷ theo D-006 |

## 2b. Dữ liệu đã dùng (đóng băng; sha256 trong `bench/datasets_manifest.json`)
- J1.5/J2.0/J2.2 (D-002, D-008): OpenML-CTR23 — concrete 44959, airfoil 44957, energy_efficiency 44960 (bỏ cooling_load =
  rò rỉ), abalone 44956, white_wine 44971 (ghi "wine_quality"), california_housing 44977 (lấy mẫu 5000, seed 2026).
  J2.0 dùng concrete, wine_quality, california + SYN-MIX n = 10 000.
- J2.6 (D-010): OpenML-CC18 nhị phân — wdbc 1510, blood-transfusion 1464, diabetes 37, qsar-biodeg 1494, banknote 1462,
  spambase 44; lớp dương = lớp thiểu số; 5 split 80/20 phân tầng.
- J2.4: brazilian_houses (miền OOD: Sao Paulo, Rio de Janeiro, Belo Horizonte), cps88wages, health_insurance, kings_county.
- TabArena-v0.1 (D-011, `bench/frozen_lists.json`): 35 bộ đủ điều kiện (hồi quy/nhị phân, n ≤ 50 000, d ≤ 200), hoán vị
  seed 2026. Cột định danh → mã thứ tự (giới hạn cho kernel; xem hướng b, M2).
  - Dev (20; B = nhị phân, R = hồi quy): blood-transfusion-service-center (B, n=748, d=4), wine_quality (R, n=6497, d=12), churn (B, n=5000, d=19), diabetes (B, n=768, d=8), taiwanese_bankruptcy_prediction (B, n=6819, d=94), healthcare_insurance_expenses (R, n=1338, d=6), jm1 (B, n=10885, d=21), Amazon_employee_access (B, n=32769, d=9), airfoil_self_noise (R, n=1503, d=5), Is-this-a-good-customer (B, n=1723, d=13), houses (R, n=20640, d=8), heloc (B, n=10459, d=23), Fitness_Club (B, n=1500, d=6), Another-Dataset-on-used-Fiat-500 (R, n=1538, d=7), hazelnut-spread-contaminant-detection (B, n=2400, d=30), Food_Delivery_Time (R, n=45451, d=9), miami_housing (R, n=13776, d=15), seismic-bumps (B, n=2584, d=15), QSAR_fish_toxicity (R, n=907, d=6), qsar-biodeg (B, n=1054, d=41).
  - Holdout J3.2 (10, toàn nhị phân, ĐÃ BỊ ĐỌC — không dùng lại làm xác nhận): Marketing_Campaign (n=2240, d=25), credit-g (n=1000, d=20), polish_companies_bankruptcy (n=5910, d=64), bank-marketing (n=45211, d=13), NATICUSdroid (n=7491, d=86), online_shoppers_intention (n=12330, d=17), in_vehicle_coupon_recommendation (n=12684, d=24), E-CommereShippingData (n=10999, d=10), HR_Analytics_Job_Change_of_Data_Scientists (n=19158, d=12), credit_card_clients_default (n=30000, d=23).
  - Lưu ý: dev chứa airfoil, wine_quality, diabetes, blood-transfusion, qsar-biodeg (bản TabArena) trùng chủ đề với bộ
    J1.5/J2.6 — luật D-011 chỉ loại chúng khỏi holdout, không khỏi dev.
  - Chưa dùng ở đâu: Bank_Customer_Churn, coil2000_insurance_policies, physiochemical_protein, superconductivity (4 bộ);
    concrete_compressive_strength chưa vào list nhưng là bộ J1.5 (đã thấy khi phát triển).
- Tổng hợp: SYN-MIX, SYN-ADD, SYN-SHIFT, SYN-REDUND, null (bench/synth); J3.1 heavy_tail / duplicates / grouped.

## 2c. Quyết định D-001…D-017 (chi tiết `state/DECISIONS.md`)
| D | Nội dung | Ai |
|---|---|---|
| D-001 | Job sóng 1 (J1.1–J1.4, J1.6) chạy cục bộ (mỗi job < 10 phút trên 4 vCPU), còn lại lên Kaggle | agent |
| D-002 | Phiên bản bộ dữ liệu J1.5 = OpenML-CTR23 (id ở §2b), đóng băng trước khi chạy | agent |
| D-003 | Chạy đầu cơ (spec): job chạy trước gate, chỉ nhận nếu gate PASS cùng defaults_hash/code_sha | agent |
| D-004 | novelty_gate true → false (J1.4), defaults hash f3ea541fbf42 | luật plan I6 |
| D-005 | Giữ β = 0.5 (J1.6 MIXED) | luật plan |
| D-006 | G1b FAIL → bỏ khung Go-CLS khỏi tuyên bố, huỷ J3.6 (module `J3_6.py` còn nhưng không chạy) | luật plan |
| D-007 | EGC-TFM: đề xuất bằng kernel thay thế (S-only), chứng nhận/dự đoán bằng TFM, cột telescoping (thay cho phương án "Δ tuyến tính theo η" của IMPLEMENTATION_PLAN §4) | agent |
| D-008 | J2.0: concrete, wine_quality, california (+ SYN-MIX n = 10 000 trên GPU); bản CPU lấy mẫu 3000 | agent |
| D-009 | G1c FAIL chỉ vế HGB → theo fail_action vẫn chạy J2.0/J2.2/J2.3/J2.6; ưu tiên D20/D21 | luật plan |
| D-010 | Giao thức J2.6 (EGCClassifier §15.8, 6 bộ CC18, luật H18) | agent |
| D-011 | Đóng băng danh sách TabArena dev/holdout trước J2.1 | agent |
| D-012 | Giao thức J2.1/J3.2 (TFM hồi quy trên phần dư cho nhị phân; split 20 %; regime 500/2000/10000; 3 seed; CatBoost nếu có) | agent |
| D-013 | G1d FAIL → nhánh kernel là phép so sánh chính trong J2.1/J3.2 (`J2_1._primary()`) | luật plan, chủ dự án đồng ý thủ tục |
| D-014 | Dừng sau G2/G3 FAIL (không công bố) | luật plan |
| D-015 | J3.4 phân tích lỗi + J2.8x (H20 mở rộng) | chủ dự án |
| D-016 | EGC-TFMc + J3.3 + J3.7 | chủ dự án |
| D-017 | J3.3 chạy đua nhiều tài khoản, bản xong đầu tiên thắng (e07) | chủ dự án |

## 3. Phát hiện chi tiết

### 3.1 Tính hợp lệ (positive, trừ trùng lặp)
- J1.1: e-process giữ α anytime dưới null xấu nhất (heavy_upper .021, beta_skew .0135, discrete3 .021, skewed .0135,
  rademacher .022, small_var 0). Power 0.9945 (mean 0.05).
- J1.2: không có hợp nhất sai nào; quan trọng: SYN-REDUND (memory đã biểu diễn được tín hiệu) cũng 0 bước ⇒ khử trùng lặp
  Δ = h − W h hoạt động (H03).
- J3.1: **bản ghi trùng i.i.d. phá tính hợp lệ** (0.175). Giả thuyết cơ chế (chưa kiểm): cùng hàng xuất hiện ở cả S và V
  ⇒ memory trên S "nhớ" nhãn của V ⇒ hệ kép cải thiện thật trên V nhưng không cải thiện trên quần thể. Grouped (không
  i.i.d.) và heavy_tail đạt. Sửa đề xuất: tách S/V theo nhóm hàng trùng. Định nghĩa "duplicates" i.i.d. hay không vẫn là
  câu hỏi mở cho chủ dự án (STATE Blocker).

### 3.2 EGC so với bộ nhớ của chính nó (positive)
- J1.5 (6 bộ CTR23, 5 split): EGC = memory khi 0 bước (abalone, energy), tốt hơn khi có bước: airfoil 2.215 vs 2.384
  (15.8 bước), california 52 076 vs 59 227 (28.8), concrete 5.22 vs 5.66 (12.8); wine 0.6808 vs 0.6801 (6.4 bước, ngang).
- J2.6 phân loại: banknote 0.031 vs 0.131, spambase 0.151 vs 0.243; 4 bộ 0 bước = memory.
- J3.4 thăm dò (sau khi thấy dữ liệu, không xác nhận): kernel 30 bộ: kém 1/30 (QSAR_fish_toxicity), tốt 13/30; nhị phân
  22 bộ: kém 0/22, tốt 11/22.
- J2.1 cho thấy đóng góp hợp nhất khi có bước: Amazon 0.2225 vs memory 0.2292, churn 0.249 vs 0.263, houses 0.2625 vs
  0.2825; J3.2: NATICUSdroid 0.216 vs 0.255, polish 0.196 vs 0.224, online_shoppers 0.280 vs 0.295.

### 3.3 So với SOTA (negative)
- J2.1 (20 bộ dev TabArena, n ∈ {500, 2000, 10000}): kernel EGC kém TFM 2–106 % (airfoil +106 %, hazelnut +70 %, churn
  +53 %, taiwanese +37 %, miami +27 %). EGC-TFM hồi quy = TFM (0 bước); EGC-TFM nhị phân kém TFM (memory logit).
  CatBoost/HGB cũng thường kém TFM; TFM tốt nhất ở hầu hết bộ.
- J3.2 (10 bộ holdout, toàn nhị phân): kernel EGC kém 3–79 % (polish +79 %, NATICUS +36 %); EGC-TFM kém 8/10.
- J1.5: thua HGB > 10 % ở airfoil/concrete/energy (G1c vế HGB).
- Trung vị chênh lệch tương đối so với TFM (điểm = RMSE hồi quy / log-loss nhị phân; dương = kém hơn TFM):
  J2.1 dev — EGC-TFM +1.0 %, CatBoost +6.9 %, kernel EGC +10.0 %, Memory +10.0 %, EGC-cert +11.5 %, ECL-v1 +13.0 %, HGB +30.4 %;
  J3.2 holdout — EGC-TFM +3.5 %, CatBoost +5.7 %, kernel EGC +9.8 %, EGC-cert +11.1 %, ECL-v1 +12.3 %, Memory +13.0 %, HGB +24.0 %.
  "-cert" = bộ dự đoán đã chứng nhận trên S (có bảo đảm); bản không hậu tố = refit trên S∪V (không bảo đảm, tốt hơn).
  CatBoost có trong image và đã chạy (D-012). HGB mặc định có log-loss kém (không hiệu chỉnh).
- Khoảng cách kernel EGC → TFM thường **tăng theo n** (TFM tận dụng dữ liệu tốt hơn): Amazon +5/+10/+22 % (n 500/2000/10000),
  churn +37/+69 %, jm1 +4/+8 %, wine +3/+8 %; ngoại lệ Food_Delivery_Time (+4 → −1 %, EGC tốt hơn ở n = 10 000) và miami (giảm).

### 3.4 Ablation J2.2 (7 bộ, OFAT quanh mặc định; rel diff > 0 = biến thể tệ hơn)
| Biến thể | rel diff TB | CI | Ghi chú |
|---|---|---|---|
| no_gate (hợp nhất toàn bộ đường S) | **−0.053** | [−0.111, −0.006] | tốt hơn TB 5 % (energy −20 %, airfoil −12 %), Holm p = 0.47 ⇒ không "thắng" theo luật — **cổng có thể quá bảo thủ ở n nhỏ** |
| naive_oof | +0.034 | [−0.014, 0.105] | ngoại suy SYN-MIX **+47.6 %** tệ hơn ⇒ cross-fit trung thực cần cho ngoại suy |
| beta0 | +0.014 | [−0.008, 0.049] | ngoại suy +22.7 % tệ hơn |
| no_novelty (= bật novelty) | +0.037 | [0.013, 0.068] | bật cổng mới lạ tệ hơn (khớp D-004) |
| no_refit | **+0.107** | [0.040, 0.182] | refit quan trọng (H23) |
| residual_gain_fixed | không chạy | — | ⇒ C2 "không có bằng chứng" ở J3.7 |

### 3.5 Cơ chế (chủ yếu negative)
- Go-CLS (H05) bác bỏ: bước chứng nhận không đơn điệu theo σ (14.4/17.6/0). H22 giữ: ở SNR thấp hợp nhất toàn phần tệ hơn có
  cổng (1.882 vs 1.658). Amnesia phân bậc (H11, J1.7) ủng hộ.
- J2.3: SYN-MIX gain tuyệt đối 0.000 (n300, 0 bước) → 0.523 (n1000, 15.2 bước) → 0.429 (n5000, 32 bước) ⇒ cực đại nội tại
  ở 1000 theo luật (gain tương đối vẫn tăng: 0 → 41 % → 47 %); SYN-ADD gain tương đối 23/57/72 %, tuyệt đối tăng tới 5000 ✗. Độ dốc log-log: MIX EGC −0.39 vs memory −0.18; ADD EGC −0.39 vs memory −0.035 ⇒ **EGC học nhanh hơn memory
  rõ rệt** trên cấu trúc cộng tính (positive phụ, dù H06 FAIL).
- J3.5 (H21): d = 5 → 20: memory gần như ngừng học (0.569 → 0.522 khi n 500 → 4000), EGC vẫn học (0.307 → 0.158). Luật
  "độ dốc EGC không đổi theo d" FAIL (+0.13), nhưng thay đổi nhỏ hơn memory (+0.18) ⇒ ủng hộ một phần Mệnh đề 9.
- J2.4: brazilian_houses EGC gap nhỏ hơn memory (24 bước), health_insurance (0.3 bước) ✓; cps88wages (0 bước, hoà) ✗,
  kings_county (32 bước) ood_ratio EGC 1.41 vs memory 1.26 ✗ — hợp nhất nhiều không đảm bảo ngoại suy tốt.
- J2.7: khối được chứng nhận đúng feature (0.82–0.89) nhưng không đúng thành phần (0.29–0.40), không ổn định giữa seed
  (Jaccard 0.18) ⇒ G **không** nên diễn giải như "quy luật thật" (I35 rủi ro "G nhỏ / sai thành phần").
- J1.6: β đánh đổi trong vùng ↔ ngoài vùng; J1.4: cổng mới lạ không giúp ngoại suy.

### 3.6 Chẩn đoán thất bại J3.4 (positive về hiểu biết)
- Kernel (26/26 MEM-KERNEL): phụ MEMORY-OPTIMAL 10 (không còn phần dư học được), CAPTURED 10 (EGC đã lấy phần lớn cấu trúc thấp
  chiều; memory vẫn quá xa TFM), NO-LOW-DIM 3 (Fiat-500, healthcare, houses), LIBRARY 2 (jm1, taiwanese: phần dư học được
  bởi cây đầy đủ nhưng thư viện additive không bắt), V-SIZE 1 (churn: cap_v50 > cap_def).
- TFM nhị phân: MEM-LOGIT 14 (clf_mem_gap 0.011–1.419; hazelnut 1.42, taiwanese 0.36, churn 0.27), OTHER 3 (blood 0.006,
  heloc 0.002, credit_card 0.001 < ngưỡng 0.01). Phần dư TFM: MEMORY-OPTIMAL 16/17 ⇒ không còn gì cho G.
- Hồi quy EGC-TFM = TFM (TIE).
- Suy luận: **"chỗ cho G" tỉ lệ nghịch với sức mạnh memory** — gain_low/gain_full lớn ở bộ có memory yếu (NATICUS 0.25,
  polish 0.26, churn 0.24, hazelnut 0.17) và ≈ 0 với TFM. Đây là mâu thuẫn trung tâm cho hướng (b).

### 3.7 Phân loại với logit TFM (J2.1c, negative-trung tính)
- Memory = logit TabICL gốc ⇒ 121/123 unit 0 bước; AUC trùng TFM tới 1e-9. Theo luật khoá: dev kém 1 / tốt 3, holdout kém 3 /
  tốt 2 "có ý nghĩa" — tất cả trên chênh lệch cỡ sai số số (CI bootstrap hẹp). Kết luận: thiết kế đúng (không làm hại TFM)
  nhưng không thêm giá trị; luật "có ý nghĩa" cần ngưỡng tối thiểu (bài học cho giao thức sau: thêm margin tuyệt đối).

### 3.8 Chi phí (H20)
- J2.8 (n = 1k/5k/20k): kernel EGC 6/53/1 517 s (RAM 0.26/1.5/19 GB); EGC-TFM 3.8/10/76 s (GPU 1.4/3.4/13 GB); TFM 0.8/0.9/1.5 s;
  HGB ~0.3–0.6 s; memory-only kernel 0.4/22/1 150 s. Refit chiếm 951 s/1 517 s ở kernel n = 20k.
- J2.8x: số mũ thời gian: kernel EGC 1.71, memory-only 2.33, EGC-TFM 1.27, TFM 0.50, HGB ~0.
- J2.0 (G1d): EGC-TFM/TFM 8.3–43.5× ⇒ chi phí là nút thắt thứ hai sau độ chính xác.

## 4. Giả thuyết H01–H24: trạng thái cuối
| H | Nội dung ngắn | Trạng thái | Bằng chứng |
|---|---|---|---|
| H01 | e-process hợp lệ anytime | **Ủng hộ** | J1.1 |
| H02 | hợp nhất sai ≤ α đầu-cuối | Ủng hộ (i.i.d.); **bác bỏ khi có bản ghi trùng** | J1.2, J3.1 |
| H03 | khối dư thừa không được chứng nhận | **Ủng hộ** | J1.2 redund 0/100 |
| H04 | EGC ≥ memory trên dữ liệu thật | Ủng hộ (J1.5 6/6); thăm dò 1/30 kém | J1.5, J3.4 |
| H05 | bước giảm đơn điệu theo σ | **Bác bỏ** | J1.3 |
| H06 | gain cực đại ở n vừa | Bác bỏ (MIX có, ADD không) | J2.3 |
| H07 | β = 0.5 tốt hơn ngoại suy | Không ủng hộ (MIXED) | J1.6 |
| H08 | cổng mới lạ giúp ngoại suy | **Bác bỏ** | J1.4, J2.2 |
| H09 | EGC thu hẹp gap OOD thật | Không ủng hộ (2/4), chưa bác bỏ | J2.4 |
| H10 | kernel EGC ≤ 1.1× HGB ≥ 4/6 | Không kết luận (3/6) | J1.5 |
| H11 | amnesia phân bậc | **Ủng hộ** | J1.7 |
| H12 | EGC-TFM không kém TFM, thắng ≥ 20 % | **Bác bỏ** | J2.1, J3.2 |
| H13 | gain tập trung ở bộ cấu trúc thấp chiều | Chưa kiểm chính thức; định tính phù hợp (gain lớn ở bộ có gain_low lớn) | J3.4 |
| H14 | mọi thành phần đóng góp không âm | Ủng hộ (luật), nhưng no_gate tốt hơn TB 5 % | J2.2 |
| H15 | G ổn định hơn memory giữa môi trường | Nghiêng ủng hộ (lesion gap 3/4) | J2.4 |
| H16, H17 | khối LLM | Chưa kiểm (J2.5 không chạy) | — |
| H18 | phân loại EGC ≥ memory | **Ủng hộ** (6/6; thăm dò 0/22 kém) | J2.6, J3.4 |
| H19 | khối = thành phần thật | **Bác bỏ** (0.29–0.40) | J2.7 |
| H20 | n = 20 000 < 30 phút | **Ủng hộ**; n = 50k chỉ EGC-TFM; 100k không | J2.8, J2.8x |
| H21 | độ dốc EGC ít phụ thuộc d | Bác bỏ theo luật, ủng hộ một phần (thay đổi nhỏ hơn memory) | J3.5, J2.3 |
| H22 | không cổng tệ hơn ở SNR thấp | **Ủng hộ** | J1.3 |
| H23 | refit cải thiện | **Ủng hộ** (no_refit +10.7 %) | J2.2 |
| H24 | nút thắt = memory hấp thụ tín hiệu | Phần max_steps: smoke; phần "memory yếu hơn": chưa; J3.4 cho thấy nút thắt là memory (theo hướng ngược: memory quá yếu so với TFM) | J3.4 |

## 5. J3.7 — kiểm toán tuyên bố Mục 29 (`results/J3.7/claims_audit.md`)
C1 (kiểm soát lỗi α, kể cả REDUND/đối kháng) REFUTED (J3.1); C2 (dư thừa không chứng nhận, khác residual_gain_fixed) KHÔNG
CÓ BẰNG CHỨNG (biến thể không chạy); C3 (lượng hợp nhất tự điều chỉnh) REFUTED; C4 (EGC-TFM không kém TFM) REFUTED; C5 (cổng
mới lạ cải thiện ngoại suy) REFUTED; C6 (lợi ích lớn nhất ở n vừa) REFUTED; C7 (tốc độ học thấp chiều) REFUTED ⇒ **0/7**.
Ngoài Mục 29: H18 ỦNG HỘ, H20 ỦNG HỘ; H04, H09, EGC-TFMc, Repro không. Lưu ý giới hạn của audit: H04 được ánh xạ vào kết quả
gate J1.5 (FAIL do vế HGB) dù vế H04 của J1.5 đạt 6/6 — đọc bảng §4 cho trạng thái đúng của H04.

## 6. Tái lập (J3.3, D-016/D-017)
- Phần A (91 unit cố định `experiments/jobs/J3_3_units.json`, seed 3303; chạy trên e07 RTX, 303 s, 91/91 unit, 0 lỗi):
  J3.2 72/72 khớp, J2.1 70/72 (dev-jm1-n500-s1-k: AUC EGC 0.667335 vs 0.667338, EGC-cert 0.663509 vs 0.663498 — vượt
  1e-6 tương đối). Version gap (luật: không so công bằng được): J1.1/J1.2/J1.3 ("-wip"), J2.0/J3.1/J3.5 ("-dirty"),
  J1.5/J2.6 (code ecl/bench đã đổi). Dù vậy khớp: J1.1 7/7, J3.1 8/8, J3.5 8/8, J1.5 33/40, J2.6 35/40; không khớp:
  J1.2 0/8, J1.3 0/32, J2.0 0/4.
- Phần B (`ops/repro_tables.py`, clone sạch HEAD, chạy lại merge): 21/21 bảng giống hệt.
- Bài học: luôn commit trước khi chạy (code_sha sạch); kernel nhánh CPU nhạy ~1e-6 (BLAS/threads) ⇒ dung sai 1e-6 quá chặt
  cho AUC kernel; T4 vs RTX có thể lệch số TFM (lý do D-017 ghi phần cứng).

## 7. Suy luận xuyên suốt (để định hướng)
1. **Phân tách được hai câu hỏi**: (i) cơ chế chứng nhận có an toàn không — có (trừ trùng lặp); (ii) có làm mô hình tốt hơn
   SOTA không — không, vì memory yếu và vì TFM để lại phần dư không học được.
2. **Mâu thuẫn trung tâm**: giá trị của G ~ phần cấu trúc thấp chiều memory *chưa* nắm; memory mạnh nắm gần hết ⇒ G = 0.
   Do đó EGC có giá trị nhất ở chế độ memory rẻ/yếu: d lớn n nhỏ (J3.5), cấu trúc cộng tính (J2.3: EGC dốc hơn).
3. **Cổng có thể quá bảo thủ** (no_gate −5 % TB ở J2.2, CI loại 0) — nhưng no_gate mất bảo đảm; đường hướng D19 (switching
   tiền định) và I17 (hợp nhất từng phần) là chỗ thử.
4. **Cross-fit trung thực và refit là hai thành phần có giá trị đo được** (naive_oof +47.6 % ngoại suy, no_refit +10.7 %).
5. **Giải thích (G = quy luật) yếu**: đúng feature, sai thành phần, không ổn định ⇒ không bán EGC như công cụ khám phá.
6. **Chi phí**: kernel chính xác không mở rộng quá 20k; EGC-TFM 8–44× TFM ⇒ memory mới phải tuyến tính + xấp xỉ hạng thấp.
7. **Luật thống kê**: CI bootstrap hẹp biến chênh lệch 1e-9 thành "có ý nghĩa" (J2.1c) ⇒ giao thức sau thêm margin tối thiểu.

## 7b. Lý thuyết ↔ bằng chứng (`docs/plan/THEORETICAL_ANALYSIS.md`)
| Kết quả lý thuyết | Bằng chứng thực nghiệm |
|---|---|
| Định lý 1–5 (hợp lệ e-process: một chứng nhận, path, baseline, fresh, reuse) | J1.1 PASS (null ≤ α, power 0.9945) |
| Định lý 6 (cổng trên hệ kép) + Hệ quả 2 (không tệ hơn memory, chỉ cho mô hình fit trên S) | J1.2 PASS; J1.5/J2.6 6/6; thăm dò 1/30 kém (QSAR_fish) — lưu ý số so sánh là bản refit, vốn KHÔNG có bảo đảm |
| Mệnh đề 10 (dư thừa không được chứng nhận) | J1.2 redund 0/100 ✓; J2.0/J2.1c: memory TFM ⇒ 0 bước (dư thừa xấp xỉ) |
| Mệnh đề 11 (cổng mới lạ) | hợp lệ nhưng không có ích thực nghiệm (J1.4, J2.2) |
| Mệnh đề 5 (số mẫu để chứng nhận ~ 4.26 s²/μ² (log 1/a* + 3)) | giải thích 0 bước ở n nhỏ (J2.3 n = 300; nhiều bộ TabArena n = 500) |
| Mệnh đề 9 (giảm tốc độ nhờ hợp nhất, phác thảo) | ủng hộ một phần: EGC dốc hơn memory (J2.3), ít phụ thuộc d hơn nhưng vẫn phụ thuộc (J3.5) |
| Mệnh đề 12 (lợi ích triệt tiêu ở hai đầu; (b) memory nhất quán ⇒ gain → 0) | (b) khớp hoàn toàn với memory TFM (0 bước) — gốc lý thuyết của mâu thuẫn trung tâm hướng (b); (a) cực đại nội tại chỉ thấy ở SYN-MIX (J2.3) |
| Mệnh đề 6 (khối nhiễu không được chứng nhận, nhưng chứng nhận ở mức đoạn ⇒ "đi nhờ") | J2.7 precision thành phần thấp (0.29–0.40) dù theo feature cao |
| Mệnh đề 7 (witness = gradient hàm; RWK) | chưa kiểm — nền cho M3/RFM ở hướng (b) |
| Mệnh đề 8 (cross-fit trung thực; OOF ngây thơ thiên lệch) | J2.2 naive_oof: ngoại suy +47.6 % |
| Hệ quả 1 (cải thiện an toàn so với f0) | không áp dụng cho refit; refit tốt hơn S-only (no_refit +10.7 %) nhưng không có bảo đảm |
| Nhiệm vụ lý thuyết còn mở | T-1 (bản hữu hạn mẫu của Mệnh đề 5, Mục 31 của plan); Mệnh đề 9, 12(a) còn là phác thảo |

## 8. Hướng phát triển
- **(a) Dừng**: hồ sơ hoàn chỉnh, kết quả âm đã ghi.
- **(b) Bộ nhớ mạnh hơn (đề xuất chính)**: `docs/DIRECTION_B_STRONGER_MEMORY.md` — M1 ARD, M2 kernel theo kiểu dữ liệu/rank,
  M3 RFM/AGOP, M4 kernel trên embedding TabICL không nhãn, M5 TFM tuyến tính hoá (Jacobian nhãn), M6 Nyström/kNN, M7 tổ
  hợp smoother, C1 phân loại trên embedding; giả thuyết HB1–HB9; JB0–JB5; điểm dừng.
- **(c) Báo cáo kết quả âm / phương pháp luận**: "cổng e-process hợp lệ nhưng không thắng TFM; vì sao" + bài học trùng lặp.
- Backlog gốc còn mở (EXECUTION/RESEARCH_MASTER_PLAN §backlog): D16 rank memory, D17 cổng bất biến đa môi trường, D18 nén
  ngữ cảnh, D19 switching tiền định, D20 replay/chứng nhận chủ động (n nhỏ), D21 metric RFM/witness, D22 conformal + martingale
  posterior, D23 khối do memory gợi ý (J3.4: LIBRARY 2 bộ), D24 khối ký hiệu/thứ nguyên, D25 học liên tục/giải hợp nhất,
  D26 kiểm toán SOTA bằng e-values (độc lập — có thể làm ngay, dùng chính engine đã hợp lệ), D27 cổng đối xứng, D28 e-process
  vs selective inference, D29 ngân sách mô tả/cận nén. Ý tưởng I01–I50: `docs/plan/RESEARCH_IDEAS.md`.
- Ý tưởng nảy ra trong quá trình chạy (chưa có trong plan): tách S/V theo nhóm trùng (J3.1); margin tối thiểu trong luật
  "có ý nghĩa"; M4/M5 ở trên; đo đường biên độ chính xác memory ↔ chỗ cho G (HB2).

## 9. Công việc tiếp theo (thứ tự đề xuất)
1. Chủ dự án chọn (a)/(b)/(c). Nếu (b): duyệt `docs/DIRECTION_B_STRONGER_MEMORY.md`, ghi D-018, khoá giao thức.
2. Sửa trùng lặp S/V + job J3.1 mới; quyết định định nghĩa "duplicates" (i.i.d. hay không).
3. Đóng version gap: chạy lại J1.1–J1.3, J1.5, J2.0, J2.6, J3.1, J3.5 trên code đã commit; chạy lại J3.3 (nới dung sai kernel
   AUC hoặc cố định threads — quyết TRƯỚC khi chạy).
4. Đóng băng holdout mới (holdout J3.2 đã bị đọc).
5. Quyết blocker cũ: giấy phép TabPFN-2.5; định nghĩa precision J2.7 (chặt hay theo feature); ngưỡng G1d tuyệt đối/tương đối.
6. Hướng (b): JB0 → JB-V → JB1 → JB2 → JB3–JB5.

## 10. Vận hành (để chạy tiếp)
- Lệnh: `python ops/make_plan.py` (sinh `ops/plan.json`), `python ops/kq.py loop ops/plan.json` (nền, `run_in_background`,
  timeout 7 200 000 ms; bị giết ở giới hạn 2 h nền ⇒ khởi động lại), `python ops/kq.py status`, `python ops/merge.py <job>`,
  `python ops/repro_tables.py`, `python ops/claims_audit.py`. Dừng loop: `touch $SCRATCH/kqwork/stop`.
- State bền: `$SCRATCH/kqwork/` (state.json, events.log); bản ẩn danh `ops/state_anon.json`. Kiểm loop sống:
  `ps -eo pid,etime,cmd | grep "[k]q.py loop" | grep -v "bash -c"` (`pgrep -f` tự khớp chính lệnh chờ).
- Tài khoản (chỉ alias trong repo; token ở `$SCRATCH/secrets/accounts.tsv`, chmod 600, cột user/token/kinds/role):
  e01, e02 CPU+T4 (ngoại lệ chủ dự án 2026-12-12; e01/e02 xin RTX nhiều lần chỉ nhận máy CPU — NO_GPU); e03 RTX ổn định (dự
  phòng); e04–e07 thêm 2026-12-12 (CPU+GPU, có kernel `v17-*` của dự án khác — không đụng). Kết quả probe: e02 T4 DONE (08:40),
  e03 RTX DONE, e07 nhận RTX trong 1 phút (chạy J3.3); e01 T4, e04–e06 RTX xếp hàng > 1 h không được cấp ⇒ huỷ. RTX khan theo giờ.
- Luật: 2 GPU + 5 CPU/tài khoản, lấp e01 trước; Q_TIMEOUT RTX/T4 60 phút, CPU 25 phút (`cpu_bad`); chỉ huỷ kernel `ecg-*`
  chắc chắn QUEUED (bản J3.3 dư trên e02 đang RUNNING được để tự kết thúc, kết quả không dùng).
- Kernel J3.3 dư trên e02 (T4) đã RUNNING khi dừng loop: không huỷ (luật), không tải kết quả; kiểm `kaggle kernels status` nếu cần dọn.
- Kết quả mới phải ghi vào `knowledge/findings/{positive,negative}_findings/egc_v2.md` (quy ước knowledge/).
- Script ≤ 900 KB ⇒ dữ liệu lớn qua dataset @ASSETS (ref thật chỉ ở `kqwork/assets_ref.txt`; đã có bản chứa 12 npz OpenML).
- Ước lượng thời gian job dư nhiều (J3.3 ước 1.08 h, chạy 5.5 phút) ⇒ đừng dựa est_s để hứa thời điểm.
- Trước MỖI commit: `git grep --cached -nE "KGAT_[A-Za-z0-9]{6}|<tên tài khoản thật>"` phải rỗng (tên lấy từ cột 1 file secrets).
- Thống kê hàng đợi (ledger `ops/state_anon.json`, 42 lần đẩy): RTX e03 trung vị 17.9 phút (tối đa 20), RTX e07 0.9 phút,
  CPU e02 0.8 phút, CPU e01 3.2 phút. e01/e02 xin RTX nhiều lần chỉ nhận máy CPU (NO_GPU, QL-A51) ⇒ TIER-COOL ⇒ đổi sang T4.
- Probe: `experiments/jobs/J0_CPU.py`, `J0_GPU.py` (in phiên bản gói, GPU, image) — chạy trước khi dùng một tài khoản mới.
- Chỉ thị thường trực của chủ dự án (giữ cho phiên sau): tiết kiệm token/ngữ cảnh; lỗi môi trường/tài khoản báo ngay
  (PushNotification); hết hạn mức thì tự chạy tiếp khi reset; chạy xong thì tự dừng; GPU = RTX PRO 6000 (T4 chỉ e01/e02);
  hỏi trước khi đổi hướng/mở PR/xoá dữ liệu/viết lại lịch sử.
- Kiến thức kế thừa từ repo Quantization-AI- (nhiệm vụ gốc): `knowledge/` (quy tắc tối ưu T1–T10, quy tắc vận hành,
  kinh nghiệm lỗi/tốt, findings V9–V17, mẫu biểu); ánh xạ bài học → cơ chế: `docs/OPS_PLAYBOOK.md`.
- Bài học vận hành đầy đủ: `docs/OPS_PLAYBOOK.md`; kinh nghiệm kế thừa: `knowledge/` (tra ID bằng grep).

## 11. Bản đồ file
- Code: `ecl/` (egc.py KernelMemory+EGC, egc_clf.py, egc_tfm.py, egc_tfm_clf.py, egc_tfm_clf_offset.py, memory_tfm.py,
  evalue.py, candidates.py, losses.py, core.py; `_reference/` bản gốc không sửa), `bench/` (synth, stats, datasets +
  `datasets_manifest.json`, `frozen_lists.json`), `experiments/runner.py`, `experiments/jobs/J*.py`, `tests/` (28 test, gồm
  tương đương bit), `ops/` (kq.py, make_plan.py, merge.py, repro_tables.py, claims_audit.py).
- Kết quả: `results/<job>/{rows.jsonl,status.json}`, `results/raw/<job>/<shard>/`, `results/confirm/`, `results/J3.4/failures.md`,
  `results/J3.3/tables.json`, `results/J3.7/claims_audit.md`.
- Quyết định/trạng thái: `state/DECISIONS.md`, `state/STATE.md`, `state/gate_decisions.json` (J2.0 run_dependants, D-013).
- Kế hoạch gốc: `docs/plan/*` (RESEARCH_MASTER_PLAN, EXPERIMENT_REGISTRY.json, EXECUTION_PLAN.yaml, ALGORITHM_SPECIFICATION,
  THEORETICAL_ANALYSIS, HYPOTHESES, RESEARCH_IDEAS), `docs/IMPLEMENTATION_PLAN.md`, `docs/PLAN_7H.md`.

## 12. Hạn chế đã biết (ghi rõ để không bị hiểu sai)
- Nhị phân EGC-TFM (D-012) không có hệ 0 bước = TFM gốc ⇒ so sánh G2/G3 phần TFM nhị phân bất lợi từ thiết kế.
- G1d diff dùng ngưỡng tuyệt đối 1e-4 (california thang 1e5) — giữ luật, báo như đã chạy.
- J3.4 và các đọc H04/H18 trên TabArena là thăm dò sau khi thấy dữ liệu.
- TabPFN-2.5 chưa dùng (giấy phép); CatBoost chỉ khi có trong image.
- Holdout J3.2 đã bị đọc ⇒ không dùng lại làm xác nhận.
