> **Cập nhật 2026-12-14:** kết quả mới nhất (V3, V4, V5.1 CSRA) ở `research_v5/HANDOFF_V5.md`; V3: `research_v3/STATUS_V3.md`; V4: `research_v4/STATUS_V4.md`.

# HANDOFF — ECG / EGC v2.0 (Evidence-Gated Consolidation) — tài liệu chuyển giao đầy đủ

Ngày: 2026-12-12. Trạng thái: **mọi job đã chạy xong; G2 và G3 FAIL ⇒ không công bố (D-014); orchestrator đã dừng.**
Hướng tiếp theo được đề xuất: (b) bộ nhớ mạnh hơn — `docs/DIRECTION_B_STRONGER_MEMORY.md`.
Nguồn sự thật: `results/<job>/status.json` (gate), `state/DECISIONS.md` (D-001…D-018), `state/STATE.md`, `docs/plan/`
(kế hoạch gốc, giả thuyết H01–H24, ý tưởng I01–I50, backlog D16–D32, hướng đột phá B1–B3 §28). Số trong tài liệu này chép từ các file đó.

**Mục lục theo nội dung yêu cầu:** thí nghiệm & kết quả → §2 (mọi job/gate), §3 (chi tiết), §3.9 (số liệu từng job);
findings positive/negative → §3.0 (chỉ mục) + `knowledge/findings/{positive,negative}_findings/egc_v2.md`; giả thuyết → §4
(H01–H24) và HB1–HB9 (`docs/DIRECTION_B_STRONGER_MEMORY.md`); suy luận → §7, §7b; hướng phát triển → §8, §8b; công việc tiếp
theo → §9, §9b (việc của chủ dự án); vận hành → §10; hạn chế → §12; lịch sử kiểm toán tài liệu → §13; bổ sung vòng 4 → §14; vòng 5 (lỗi code reducer, sửa giao thức hướng b) → §15.

---------------------------------------------------------------------------------------------------------------------

## 0. Đọc nhanh (5 dòng)
1. Cơ chế chứng nhận **hợp lệ** (G0 PASS, G1a PASS: 0/600 hợp nhất sai; null/redund 0/…), trừ dữ liệu có **bản ghi trùng**
   (J3.1: 0.175 > 0.096).
2. Trên dữ liệu thật, **EGC không tệ hơn có ý nghĩa so với bộ nhớ của chính nó** (ước lượng điểm có lúc kém rất nhẹ: J1.5 wine +0.00077, J2.3 MIX n = 300) (J1.5 6/6, J2.6 6/6; thăm dò trên TabArena thực chất 0/30 và 0/22 kém) và
   thường tốt hơn (12/30, 10/22 sau khi loại chênh lệch cỡ 1e-15) — nhưng **thua TFM** (TabICL v2) rõ ràng: kernel EGC kém có ý nghĩa 17/20 (dev), 9/10 (holdout).
3. J3.4: 26/26 thất bại nhánh kernel do **chất lượng bộ nhớ kernel**; nhánh TFM: phần dư TFM gần như không học được ⇒ phần lớn 0 bước (J2.0, J2.1c 0 bước; J2.1/J3.2 có bước ở Food_Delivery, Amazon, NATICUS, E-Com…, §13 A6).
4. Các tuyên bố cơ chế (Go-CLS đơn điệu, cực đại ở n vừa, cổng mới lạ, β, khôi phục cấu trúc, độ dốc độc lập d) **không
   được ủng hộ**; J3.7: **0/7 tuyên bố Mục 29**. Được ủng hộ: H01, H02/H03 (i.i.d., không trùng hàng), H04 (EGC ≥ memory của chính nó), H11, H18, H20, H22, H23 (H14 'ủng hộ' theo luật nhưng luật không thể bác bỏ — §13 A10).
5. Tái lập (J3.3): 2 job cùng phiên bản: J3.2 khớp 72/72, J2.1 70/72 (2 hàng KHÔNG khớp, lệch 4e-6/1.6e-5 > dung sai 1e-6), 8 job có version gap; 21/21 bảng dựng lại giống hệt.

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

### 1b. Lưu ý phương pháp và cấu hình (chuyển từ §13.2)
- **Split phân loại phân tầng theo y** ⇒ việc tách S/V đọc nhãn y_V; test bất biến I2 phải cố định split (`ecl/egc_clf.py:156`).
  Ghi vào I1/I2; test cho memory mới (hướng b) phải làm tương tự.
- **Cấu hình TFM khác nhau giữa job:** J2.0 use_amp = False, batch 64, n_estimators 8; J2.8/J2.8x mặc định TabICL (AMP bật) ⇒ tỉ lệ
  chi phí J2.0 và thời gian J2.8 không so trực tiếp được.
- **J2.0 chi phí theo phần cứng:** CPU: california 8.33, wine 8.45 (≤ 10) nhưng concrete 11.7 (> 10, n_train 824); RTX: california
  16.53, concrete 9.05 (≤ 10), wine 16.15, syn_mix 43.54 — TFM GPU quá nhanh nên chi phí cố
  định của đề xuất bằng kernel thay thế chiếm ưu thế.
- **Lưới checkpoint** của chế độ baseline: {1, 2, 4, …, 32} ∪ {T} ⇒ số bước chứng nhận bị lượng tử hoá và trần 32 ràng buộc.
  Chế độ monotone (`recertify("monotone")`, lịch "evidence", rho = 3) đã cài nhưng chưa từng đánh giá — §27 của plan đề xuất
  nó khi power thấp (liên quan "cổng quá bảo thủ").
- **J2.4 thiết kế:** 4 bộ = mọi bộ CTR23 có thuộc tính định danh địa lý (id 44990, 44984, 44993, 44989; mỗi bộ lấy mẫu 10 000;
  bỏ cột rò rỉ fire_insurance, property_tax, rent_amount; wght); khối zip kings_county không liền mạch địa lý (98070–98118 trộn
  ngoại ô và Seattle; tiền tố 980/981 chỉ cho 2 miền); ood_gap thưởng cho việc kém trong miền ⇒ đọc kèm ood_ratio;
  brazilian_houses có ngoại lai cực (y tới 1.12e6) chi phối RMSE; H15 chỉ có proxy lesion gap.
- **H20 mơ hồ:** plan ghi "Nyström hoặc TFM" ⇒ có thể chỉ cần 1 biến thể EGC; J2.8 báo cả luật chặt (mọi phương pháp) lẫn
  `egc_variants_feasible_n20000`. **Nyström chưa bao giờ được cài** (ALGORITHM_SPECIFICATION §19.3 yêu cầu khi n_S > 8000) — J2.8,
  J2.8x và regime n = 10 000 của J2.1 đều dùng kernel đặc.
- **J2.7 thiết kế:** CONST loại; LIN = thành phần 0; khối SHAPE/PAIR chỉ đúng khi mọi feature nằm trong 1 thành phần thật.
- **Giao thức J3.1/J2.7 đã được nhìn (smoke) trước chạy đầy đủ:** duplicates sai 2/4 seed, precision chặt ≈ 0.30 vs feature
  ≈ 0.90; câu hỏi định nghĩa chưa được trả lời, job chạy theo mặc định registry.
- **J3.2 lệch giao thức:** J3.2 chạy đầu cơ (spec; make_plan: chỉ nhận nếu G2 PASS), được merge 18:01Z TRƯỚC khi G2 (J2.1)
  được quyết lúc 18:34Z ⇒ kết quả J3.2 bị đọc trước G2; G2 rồi FAIL; J3.2 được giữ theo fail_action của G2 ("J3.2 chỉ xác nhận
  tuyên bố hẹp") nhưng phép kiểm tuyên bố hẹp chưa làm chính thức (đọc ra: 0/10 kém memory, 8/10 tốt).
- **Mặc định cũ:** J1.1, J1.2, J1.3, J1.4, J1.6, J1.7 chạy với mặc định trước D-004 (hash b883d7921697, novelty_gate = true).
- **Mặc định đầy đủ** (`configs/egc_default.json`): α 0.05, γ 0, protocol path, mode baseline, val_frac 0.4, n_folds 3,
  max_steps 32, β 0.5, họ additive {CONST, LIN, SHAPE, PAIR}, memory RBF γ = 1/median khoảng cách bình phương (mẫu 500 điểm
  của S), λ LOO trên {1e-3, 1e-2, 1e-1, 1, 10}, ngưỡng quen q05, loss Huber δ = 1.345·MAD(y_S), lưới cược geomspace(0.005, 0.9,
  20), h/m quantile 0.995, 6 feature cho PAIR, refit = phát lại G trên S∪V. **Lệch code/config:** `EGC()`/`KernelMemory()` mặc
  định familiarity = True (config false; job truyền đúng). Tuỳ chọn chưa ghi: EGCClassifier eta_max = 2, block_target
  "newton"; TFMMemory n_estimators = 8, backend tabpfn; EGCTFMOffsetClassifier inner_folds = 3; cờ naive_oof.

## 2. Kết quả toàn bộ (gate + job)

| Gate | Job | Kết quả | Số chính |
|---|---|---|---|
| G0 | J1.1 | **PASS** | 6 bộ sinh null, tỉ lệ bác bỏ 0.000–0.022 ≤ 0.0646 (α + 3SE, 2000 lần); power 0.9945 |
| G1a | J1.2 | **PASS** | null n500/n2000 0/200, redund n500/n2000 0/100; 0 bước trung bình; chạy lại với D-004 vẫn PASS (`results/confirm/J1.2_D004`) |
| G1b | J1.3 | **FAIL** | số bước σ 0.5/1/4 = 14.4/17.6/0 (không đơn điệu); EGC ≤ EGC-path ở σ = 4 ✓ (1.658 vs 1.882) |
| — | J1.4 | NOT_SUPPORTED | familiarity=True: ngoại suy +2.1 % (shift .25), +2.9 % (.5), trong vùng −0.7 % ⇒ novelty_gate=false (D-004) |
| G1c | J1.5 | **FAIL** (vế HGB) | EGC ≥ memory 6/6; ≤ 1.1×HGB chỉ 3/6 (airfoil 1.22, concrete 1.19, energy 1.26) |
| — | J1.6 | MIXED | β = 0.5: trong vùng 0.611 vs 0.618 (tốt hơn), ngoại suy 0.773/1.035 vs 0.742/1.009 (kém) ⇒ giữ β = 0.5 (D-005) |
| — | J1.7 | SUPPORT | lesion σ = 0.5: 1.56 → 0.18 → 0.06 (k = 0, T/2, T); σ = 4: phẳng 0.55 (tầm thường: T = 0 ở mọi seed, không có gì được hợp nhất — chỉ phần σ = 0.5/1 là bằng chứng) |
| G1d | J2.0 | **FAIL** | chi phí EGC-TFM/TFM 8.3–43.5× (> 10 ở 4/7 ô: concrete-CPU 11.7, syn_mix 43.5, california-GPU 16.5, wine-GPU 16.2; riêng GPU 3/4, dải GPU 9.05–43.5); diff california 1.30 tuyệt đối ở bản CPU n = 3000 (GPU: 1.56 trên S, 2.00 toàn bộ; ≈ 3e-5 so với RMSE 4.8e4, ≈ 6e-6 so với thang mục tiêu ~2e5); 0 bước mọi ô |
| — | J2.2 | SUPPORT (H14) | không biến thể nào thắng mặc định có ý nghĩa (Holm); chi tiết §3.4 |
| — | J2.3 | FAIL | SYN-MIX cực đại gain ở n = 1000 ✓; SYN-ADD gain tăng tới n = 5000 ✗; EGC dốc hơn memory cả hai ✓ |
| — | J2.4 | NOT_SUPPORTED (H09) | ood_gap EGC < memory 2/4 theo ước lượng điểm (cần ≥ 3/4; ≤ 1/4 mới bác bỏ); lesion gap nhỏ hơn 3/4 (H15) — cả 8 CI đều chứa 0 (không có ý nghĩa) |
| — | J2.6 | SUPPORT (H18) | log-loss EGC ≥ memory 6/6; tốt rõ banknote (0.031 vs 0.131), spambase (0.151 vs 0.243) |
| — | J2.7 | FAIL (H19) | precision thành phần 0.40 (n1000) / 0.29 (n5000) < 0.7; theo feature 0.89/0.82; Jaccard ổn định 0.18 |
| — | J2.8 | SUPPORT (H20) | n = 20 000: kernel EGC 1 517 s (19 GB), EGC-TFM 76 s, TFM 1.5 s, HGB 0.6 s — đều < 30 phút |
| G2 | J2.1 | **FAIL** | chính = kernel EGC (D-013): kém TFM có ý nghĩa 17/20, tốt hơn 0/20; phụ EGC-TFM: kém 9/20, tốt 1/20 |
| G3 | J3.1 | **FAIL** | duplicates 0.175 > 0.096 (29.4 bước TB, 93.5 % lần chạy có chứng nhận); heavy_tail 0, grouped 0 |
| G3 | J3.2 | **FAIL** | holdout: kernel EGC kém TFM 9/10, tốt 0; EGC-TFM kém 8/10, tốt 0 |
| (G3 theo J3_5.py và REGISTRY: J3.4/J3.5/J3.6 'Vào G3'; EXECUTION_PLAN: G3 = J3.1/J3.2/J3.3/J3.7) | J3.5 | **FAIL** | độ dốc EGC đổi theo d +0.13 (CI 0.08–0.19), nhỏ hơn memory +0.18 |
| G3 | J3.3 | **FAIL** | A: J3.2 72/72, J2.1 70/72, 8 job version gap; B: 21/21 bảng giống hệt |
| (G3 theo REGISTRY) | J3.4 | INCOMPLETE (40/43) | kernel 26/26 MEM-KERNEL; TFM nhị phân 14 MEM-LOGIT; 3 ca không quy được |
| — | J2.1c | FAIL (luật) | EGC-TFMc ≈ TFM: 121/123 unit 0 bước, |rel| trung bình theo bộ ≤ 1.3e-7 trừ credit_card 2.7e-4 (qsar-biodeg 4.6e-8); AUC theo unit lệch tới 3.4e-3; "có ý nghĩa" trên sai số số |
| — | J2.8x | INFO | n = 50 000: EGC-TFM 591 s ✓, kernel EGC 3 310 s/119 GB ✗, memory-only 2 191 s ✗; n = 100 000: EGC-TFM > 1 h ✗ |
| G3 (EXECUTION_PLAN; status.json gate G3) | J3.7 | **FAIL** (0/7) | xem §5 |
| — | J2.5 (LLM, H16/H17), J3.6 | không chạy | J2.5 mặc định bỏ (cần API LLM; PLAN_7H §6 mục 4, chủ dự án không bật); J3.6 huỷ theo D-006 |

## 2b. Dữ liệu đã dùng (đóng băng; sha256: J1.5/J2.4/J2.6 trong `bench/datasets_manifest.json`, TabArena trong `bench/tabarena_manifest.json`)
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
  - Lưu ý: dev chứa airfoil, wine_quality, diabetes, blood-transfusion, qsar-biodeg và houses (n = 20640, d = 8 — nhiều
    khả năng chính là California housing, cùng nguồn với J1.5 california_housing/J2.0; chưa đối chiếu file) trùng chủ đề với bộ
    J1.5/J2.6/J2.0 — luật D-011 chỉ loại chúng khỏi holdout, không khỏi dev.
  - Chưa dùng ở đâu: Bank_Customer_Churn, coil2000_insurance_policies, physiochemical_protein, superconductivity (4 bộ);
    concrete_compressive_strength chưa vào list nhưng là bộ J1.5 (đã thấy khi phát triển).
- Tổng hợp: SYN-MIX, SYN-ADD, SYN-SHIFT, SYN-REDUND, null (bench/synth); J3.1 heavy_tail / duplicates / grouped.

## 2c. Quyết định D-001…D-018 (chi tiết `state/DECISIONS.md`)
| D | Nội dung | Ai |
|---|---|---|
| D-001 | Job sóng 1 (J1.1–J1.4, J1.6) chạy cục bộ (mỗi job < 10 phút trên 4 vCPU), còn lại lên Kaggle — thực tế J1.5 (329 s), J2.4 (425 s), J2.6 (366 s) cũng chạy cục bộ (container numpy 2.5.3/sklearn 1.10.0; Kaggle numpy 2.1.3/sklearn 1.6.1 ⇒ bằng chứng trộn môi trường; J2.1/J3.2 gồm hàng từ 5 và 3 commit) | agent |
| D-002 | Phiên bản bộ dữ liệu J1.5 = OpenML-CTR23 (id ở §2b), đóng băng trước khi chạy | agent |
| D-003 | Chạy đầu cơ (spec): job chạy trước gate, chỉ nhận nếu gate PASS cùng defaults_hash/code_sha | agent |
| D-004 | novelty_gate true → false (J1.4), defaults hash f3ea541fbf42 | luật plan I6 |
| D-005 | Giữ β = 0.5 (J1.6 MIXED ở mức quyết định mặc định; H07 thì bị bác bỏ) | luật plan |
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
| D-018 | Errata tài liệu: H07 bác bỏ theo tiêu chí HYPOTHESES (D-005); 8.33/11.7 của D-013 là số CPU, RTX 9.05–43.5 — không đổi quyết định | agent (kiểm toán) |

## 3. Phát hiện chi tiết


### 3.0 Chỉ mục findings (chi tiết + độ tin cậy: `knowledge/findings/{positive,negative}_findings/egc_v2.md`)
- **Positive:** H01 e-process hợp lệ anytime (J1.1); H02/H03 không hợp nhất sai trên i.i.d., khối dư thừa không được chứng
  nhận (J1.2); H04/H18 EGC ≥ memory của chính nó (J1.5 6/6, J2.6 6/6, thăm dò 0/30, 0/22 kém); H11 amnesia phân bậc (J1.7);
  H22 không cổng tệ hơn ở SNR thấp (J1.3); H23 refit có giá trị (+ tín hiệu cross-fit, H14 vô nghĩa theo luật) (J2.2); H20 chạy
  được n = 20 000 < 30 phút, EGC-TFM tới 50 000 (J2.8/J2.8x); NEW-1 EGC dốc hơn memory trên cấu trúc cộng tính (do thư viện
  khối, J2.3/J3.5 — yếu); NEW-2 thất bại so với TFM là do memory (J3.4 26/26 MEM-KERNEL); NEW-3 21/21 bảng tái lập (J3.3 B).
- **Negative:** H12/C4 không theo kịp TFM (G2, G3 FAIL; "tốt 1/20" là nhiễu); NEW-4 memory TFM không để lại phần dư học được
  (0 bước); H02/C1 trùng lặp phá tính hợp lệ (J3.1 35/200); H05/C3 Go-CLS bác bỏ; H06/C6 cực đại n vừa không chắc (trần 32
  bước); H07, H08/C5 β và cổng mới lạ không giúp ngoại suy; H19 khối ≠ thành phần thật; J3.5 (luật H21/C7) độ dốc vẫn phụ thuộc d; G1d EGC-TFM quá đắt; NEW-5 cổng có thể quá bảo thủ (yếu); NEW-6 luật CI
  biến sai số số thành kết luận; NEW-7 version gap 8/10 job gate; NEW-8 bootstrap ít ô thổi phồng sai số loại I
  (25 % ở 3 ô); NEW-9 bộ so sánh tái lập J3.3 có 4 lỗi.
- **Chưa kiểm / chưa kết luận:** H09 (không ủng hộ, chưa bác bỏ; EGC ngoại suy tuyệt đối ≤ memory 4/4 theo ước lượng điểm), H10
  (3/6, không kết luận), H13, H15, H16, H17, H21 (giả thuyết), H24, HB1–HB9; Mệnh đề 7; Phỏng đoán 4.

### 3.1 Tính hợp lệ (positive, trừ trùng lặp)
- J1.1: e-process giữ α anytime dưới null xấu nhất (heavy_upper .021, beta_skew .0135, discrete3 .021, skewed .0135,
  rademacher .022, small_var 0). Power 0.9945 (mean 0.05).
- J1.2: không có hợp nhất sai nào; quan trọng: SYN-REDUND (memory đã biểu diễn được tín hiệu) cũng 0 bước ⇒ khử trùng lặp
  Δ = h − W h hoạt động (H03).
- J3.1: **bản ghi trùng phá tính hợp lệ** (0.175). Lưu ý: bộ sinh `syn_null_dup` đặt ⌈n/2⌉ hàng đúng 2 lần ⇒ mẫu là các cặp phụ thuộc, KHÔNG i.i.d. (tên "iid" trong J3_1 là nhãn sai) ⇒ vi phạm giả thiết độc lập S/V của Định lý 6, không phải phản ví dụ của định lý. Giả thuyết cơ chế (chưa kiểm): hàng sinh đôi ở cả S và V, và/hoặc làm lệch chọn λ bằng LOO ⇒ tham chiếu memory yếu đi (kiểm toán vòng 1–2). Grouped (không
  i.i.d.) và heavy_tail đạt. Sửa đề xuất: tách S/V theo nhóm hàng trùng. Định nghĩa "duplicates" i.i.d. hay không vẫn là
  câu hỏi mở cho chủ dự án (STATE Blocker).

### 3.2 EGC so với bộ nhớ của chính nó (positive)
- J1.5 (6 bộ CTR23, 5 split): EGC = memory khi 0 bước (abalone, energy), tốt hơn khi có bước: airfoil 2.215 vs 2.384
  (15.8 bước), california 52 076 vs 59 227 (28.8), concrete 5.22 vs 5.66 (12.8); wine 0.6808 vs 0.6801 (6.4 bước, ngang).
- J2.6 phân loại: banknote 0.031 vs 0.131, spambase 0.151 vs 0.243; 4 bộ 0 bước = memory.
- J3.4 thăm dò kernel 30 bộ: theo luật kém 1/30 (QSAR_fish), tốt 13/30 — nhưng QSAR (3.7e-15, 0 bước) và Fitness_Club (−6e-16) là nhiễu số ⇒ thực chất kém 0/30, tốt 12/30; nhị phân 22 bộ: kém 0/22, tốt 11/22 theo luật, thực chất 10/22 (sau khi thấy dữ liệu, không xác nhận).
- J2.1 cho thấy đóng góp hợp nhất khi có bước: Amazon 0.2225 vs memory 0.2292, churn 0.249 vs 0.263, houses 0.2625 vs
  0.2825; J3.2: NATICUSdroid 0.216 vs 0.255, polish 0.196 vs 0.224, online_shoppers 0.280 vs 0.295.

### 3.3 So với SOTA (negative)
- J2.1 (20 bộ dev TabArena, n ∈ {500, 2000, 10000}): kernel EGC kém TFM 2–106 % (airfoil +106 %, hazelnut +70 %, churn
  +53 %, taiwanese +37 %, miami +27 %). EGC-TFM hồi quy ≈ TFM (0 bước trừ Food_Delivery_Time: 24 và 4 bước ở n = 10 000, tốt hơn TFM −1.6/−1.8 % nhưng CI (−0.0093, +2.7e-9) KHÔNG có ý nghĩa; "EGC-TFM tốt 1/20" của G2 thực ra là healthcare_insurance_expenses: 0 bước, rel −1.2e-7, CI (−2.2e-7, −3.2e-8) ⇒ nhiễu số, không phải cải thiện thật); EGC-TFM nhị phân kém TFM (memory logit), có bước ở Amazon 10.1, seismic 0.7; J3.2: NATICUS 12.0, E-Com 3.0, bank 0.7, HR 0.2, polish 0.3.
  CatBoost/HGB cũng thường kém TFM; TFM tốt nhất ở hầu hết bộ.
- J3.2 (10 bộ holdout, toàn nhị phân): kernel EGC kém 3–79 % (polish +79 %, NATICUS +36 %); EGC-TFM kém 8/10.
- J1.5: thua HGB > 10 % ở airfoil/concrete/energy (G1c vế HGB).
- Trung vị chênh lệch tương đối so với TFM (điểm = RMSE hồi quy / log-loss nhị phân; dương = kém hơn TFM):
  J2.1 dev — EGC-TFM +1.0 %, CatBoost +6.9 %, kernel EGC +10.0 %, Memory +10.0 %, EGC-cert +11.5 %, ECL-v1 +13.0 %, HGB +30.4 %;
  J3.2 holdout — EGC-TFM +3.5 %, CatBoost +5.7 %, kernel EGC +9.8 %, EGC-cert +11.1 %, ECL-v1 +12.3 %, Memory +13.0 %, HGB +24.0 %.
  "-cert" = bộ dự đoán đã chứng nhận trên S (có bảo đảm); bản không hậu tố = refit trên S∪V (không bảo đảm, tốt hơn).
  CatBoost có trong image và đã chạy (D-012). HGB mặc định có log-loss kém (không hiệu chỉnh).
- Trên **dev**, khoảng cách kernel EGC → TFM thường tăng theo n (TFM tận dụng dữ liệu tốt hơn) — KHÔNG đúng trên holdout J3.2: thu hẹp ở 6/8 bộ (E-Com .16→.07, HR .071→.019, NATICUS .60→.11, bank .047→.016, credit_card .040→.023, online .24→.13; chỉ polish, in_vehicle tăng). Dev: Amazon +5/+10/+22 % (n 500/2000/10000),
  churn +37/+69 %, jm1 +4/+8 %, wine +3/+8 %; ngoại lệ Food_Delivery_Time (+4 → −1 %, EGC tốt hơn ở n = 10 000) miami +33/+22/+24 %, houses +17/+14/+22 % (không đơn điệu), heloc +3.2/+2.8 %.

### 3.4 Ablation J2.2 (7 bộ, OFAT quanh mặc định; rel diff > 0 = biến thể tệ hơn)
| Biến thể | rel diff TB | CI | Ghi chú |
|---|---|---|---|
| no_gate (hợp nhất toàn bộ đường S) | **−0.053** | [−0.111, −0.006] | tốt hơn TB 5 % (energy −20 %, airfoil −12 %), Holm p = 0.47 ⇒ không "thắng" theo luật — **cổng có thể quá bảo thủ ở n nhỏ** |
| naive_oof | +0.034 | [−0.014, 0.105] | ngoại suy SYN-MIX **+47.6 %** tệ hơn ⇒ gợi ý cross-fit trung thực có ích cho ngoại suy (chỉ 1 bộ tổng hợp × 3 split; CI trong vùng chứa 0) |
| beta0 | +0.014 | [−0.008, 0.049] | ngoại suy +22.7 % tệ hơn (SYN-MIX, 3 split, novelty_gate = false) — NGƯỢC với J1.6 (novelty_gate = true: β = 0 ngoại suy tốt hơn); bằng chứng về β mâu thuẫn, chưa kết luận |
| no_novelty (= bật novelty) | +0.037 | [0.013, 0.068] | bật cổng mới lạ tệ hơn (khớp D-004) |
| no_refit | **+0.107** | [0.040, 0.182] | refit quan trọng (H23) |
| residual_gain_fixed | không chạy | — | ⇒ C2 "không có bằng chứng" ở J3.7 |

### 3.5 Cơ chế (chủ yếu negative)
- Go-CLS (H05) bác bỏ: bước chứng nhận không đơn điệu theo σ (14.4/17.6/0). H22 giữ: ở SNR thấp hợp nhất toàn phần tệ hơn có
  cổng (1.882 vs 1.658). Amnesia phân bậc (H11, J1.7) ủng hộ.
- J2.3: SYN-MIX gain tuyệt đối 0.000 (n300, 0 bước) → 0.523 (n1000, 15.2 bước) → 0.429 (n5000, 32 bước) ⇒ cực đại nội tại
  ở 1000 theo luật (gain tương đối vẫn tăng: 0 → 41 % → 47 %); SYN-ADD gain tương đối 23/57/72 %, tuyệt đối tăng tới 5000 ✗. Độ dốc log-log: MIX EGC −0.39 vs memory −0.18; ADD EGC −0.39 vs memory −0.035 ⇒ EGC dốc hơn memory trên cấu trúc cộng tính — NHƯNG ECL-v1 (không memory) dốc hơn ở MIX (−0.465 vs −0.391), gần bằng ở ADD (−0.342 vs −0.394) ⇒ hiệu ứng đến từ thư viện khối cộng tính chứ không phải hợp nhất/memory; SYN-ADD cộng tính theo thiết kế; độ dốc từ 3 điểm (positive phụ, yếu). **Cảnh báo:** ở SYN-MIX n = 5000 cả 5/5 seed chứng nhận đúng 32 = max_steps (trần) ⇒ gain n = 5000 bị chặn; "cực đại nội tại ở 1000" có thể là do trần, không phải hiện tượng.
- J3.5 (H21): d = 5 → 20: memory gần như ngừng học (0.569 → 0.522 khi n 500 → 4000), EGC vẫn học (0.307 → 0.158). Luật
  "độ dốc EGC không đổi theo d" FAIL (+0.13), nhưng thay đổi nhỏ hơn memory (+0.18) ⇒ gợi ý (không phải kết luận): ước lượng điểm 0.134 vs 0.183 nhưng CI chồng nhau (0.075–0.189 vs 0.167–0.198); tiêu chí bác bỏ ("không khác") cũng không đạt ⇒ H21 chưa kết luận.
- J2.4 (mọi CI chứa 0 — chỉ là ước lượng điểm): brazilian_houses gap nhỏ hơn memory −28 trên 15 390 (24 bước; ood_ratio EGC lại kém 7.08 vs 6.93), health_insurance ≈ hoà (0.3 bước); cps88wages (0 bước, hoà) ✗,
  kings_county (32 bước) ood_ratio EGC 1.41 vs memory 1.26 ✗ — NHƯNG theo giá trị tuyệt đối EGC ngoại suy TỐT hơn: RMSE OOD 182 954 vs 207 798 (−12 %), trong miền
  130 712 vs 165 162; gap/ratio lớn hơn chỉ vì EGC cải thiện trong miền nhiều hơn. Cả 4 bộ: RMSE OOD của EGC ≤ memory (2 hoà) —
  điểm dương theo ước lượng điểm, không có CI cho RMSE OOD tuyệt đối.
- J2.7: khối được chứng nhận đúng feature (0.82–0.89 — bị thổi phồng: `J2_7.py:44–46` coi khối LIN luôn đúng dù LIN là ridge trên cả 15 feature) nhưng không đúng thành phần (0.29–0.40), không ổn định giữa seed
  (Jaccard 0.18) ⇒ G **không** nên diễn giải như "quy luật thật" (I35 rủi ro "G nhỏ / sai thành phần").
- J1.6: β đánh đổi trong vùng ↔ ngoài vùng; J1.4: cổng mới lạ không giúp ngoại suy.

### 3.6 Chẩn đoán thất bại J3.4 (positive về hiểu biết)
- Kernel (26/26 MEM-KERNEL): phụ MEMORY-OPTIMAL 10 (không còn phần dư học được — theo bộ học tăng cường dò HGB; nhãn phụ gán TRƯỚC khi xét capture của chính EGC, `J3_4.py:250–259`, nên mâu thuẫn dữ liệu ở seismic cap_def 0.040, bank 0.019, miami/Is-this cap_v50 0.016, Amazon gain 0 nhưng J2.1 có 10 bước), CAPTURED 10 (EGC đã lấy phần lớn cấu trúc thấp
  chiều; memory vẫn quá xa TFM), NO-LOW-DIM 3 (Fiat-500, healthcare, houses — cũng mâu thuẫn: EGC cap_def 0.012/0.042/0.098 > gain_low 0.006/0.004/0.008), LIBRARY 2 (jm1, taiwanese: phần dư học được
  bởi cây đầy đủ nhưng thư viện additive không bắt), V-SIZE 1 (churn: cap_v50 > cap_def).
- TFM nhị phân: MEM-LOGIT 14 (clf_mem_gap 0.011–1.419; hazelnut 1.42, polish 0.57, NATICUS 0.47, taiwanese 0.36, churn 0.27), OTHER 3 (blood 0.006,
  heloc 0.002, credit_card 0.001 < ngưỡng 0.01). Phần dư TFM: MEMORY-OPTIMAL 16/17 ⇒ không còn gì cho G.
- Hồi quy EGC-TFM = TFM (TIE).
- Giả thuyết HB2 (chưa kiểm theo giao thức khoá). Phân tích thăm dò sau khi thấy dữ liệu (kiểm toán vòng 4, đã tính lại): trên 30 ca
  kernel J3.4, Spearman(memory_part = khoảng cách memory→TFM, gain_low) ρ = 0.67, p = 6e-5; với gain_full ρ = 0.74, p = 3e-6 —
  cùng chiều HB2 (memory càng yếu càng nhiều chỗ cho G), nhưng n trộn (J3.4 vs J2.1), hậu nghiệm, chỉ một loại memory: "chỗ cho G" giảm khi memory mạnh lên — gain_low/gain_full lớn ở bộ có memory yếu (NATICUS 0.25,
  polish 0.26, churn 0.24, hazelnut 0.17) và ≈ 0 với TFM. Phản ví dụ cần giải thích (memory gap / gain_low): airfoil 1.056/0.078, Fiat 0.161/0.006, miami 0.265/≈0. Đây là căng thẳng trung tâm (giả thuyết) cho hướng (b).

### 3.7 Phân loại với logit TFM (J2.1c, negative-trung tính)
- Memory = logit TabICL gốc ⇒ 121/123 unit 0 bước; AUC trung bình theo bộ gần như trùng TFM, nhưng không tới 1e-9: polish 0.95178 vs 0.95234, online 0.92537 vs 0.92540, credit_card 0.77593 vs 0.77597; theo unit |ΔAUC| tối đa 3.4e-3 (4 unit > 1e-6). Theo luật khoá: dev kém 1 / tốt 3, holdout kém 3 /
  tốt 2 "có ý nghĩa" — tất cả trên chênh lệch cỡ sai số số (CI bootstrap hẹp). Kết luận: thiết kế đúng (không làm hại TFM)
  nhưng không thêm giá trị; luật "có ý nghĩa" cần ngưỡng tối thiểu (bài học cho giao thức sau: thêm margin tuyệt đối).

### 3.8 Chi phí (H20)
- J2.8 (n = 1k/5k/20k): kernel EGC 6/53/1 517 s (RAM 0.26/1.5/19 GB); EGC-TFM 3.8/10/76 s (GPU 1.4/3.4/13 GB); TFM 0.8/0.9/1.5 s;
  HGB ~0.3–0.6 s; memory-only kernel 0.4/22/1 150 s. Refit chiếm 951 s/1 517 s ở kernel n = 20k.
- J2.8x: số mũ thời gian: kernel EGC 1.71, memory-only 2.33, EGC-TFM 1.27, TFM 0.50, HGB ~0.
- J2.0 (G1d): EGC-TFM/TFM 8.3–43.5× ⇒ chi phí là nút thắt thứ hai sau độ chính xác.

### 3.9 Số liệu chi tiết theo job (chuyển từ §13.1)
- **J2.8 độ chính xác (SYN-MIX, RMSE so với f)**, n = 1k/5k/20k: kernel EGC (32 bước = trần) 0.788/0.449/0.365; memory-only
  1.236/0.907/0.610; HGB 0.723/0.463/0.341; TFM 0.451/0.231/0.164; EGC-TFM = TFM (0 bước mọi n). ⇒ Ngay trên dữ liệu dựng từ cấu
  trúc cộng tính, TFM không để lại phần dư và tốt ~2× kernel EGC (kernel EGC chỉ ngang HGB). Chi phí: tầng thời gian kernel
  n = 20k: memory 274 s, fold_memory 208 s, path 66 s, refit 951 s; EGC-TFM: path chiếm 86 %. Tỉ lệ EGC-TFM/TFM tăng theo n:
  4.7×, 11×, 49×, 171× (n = 50k).
- **J2.8x:** memory-only n = 50k 95.7 GB RAM; EGC-TFM n = 50k 22 GB RAM + 32 GB GPU; TFM n = 100k 8.9 s, 24.8 GB GPU; kernel n = 100k
  không chạy (docstring trước khi chạy ước ~80 GB; số đo 95.7–119 GB đã ở 50k ⇒ 100k cỡ ~4× hơn, nhiều giờ). Số mũ thời gian trộn phần cứng (n ≤ 20k: Kaggle 4 vCPU/RTX 4–8 thread; 50k–100k: host RTX
  48 CPU, 16 thread) ⇒ không phải luật mở rộng sạch.
- **J1.4 ngoại suy (quan trọng cho Q-B′):** EGC (fam = False) 0.764/1.041 (shift .25/.5) vs HGB 0.848/1.168, ECL-v1 0.863/1.165
  (~10 % tốt hơn); trong vùng EGC 0.617 ≈ HGB 0.617 < ECL-v1 0.692. J2.3 rmse_ex n = 1000/5000: EGC 1.112/0.962, ECL-v1
  1.180/1.106, memory 1.452/1.273. (Đảo ngược "Phát hiện 1" của prototype.)
- **J1.5:** EGC tốt hơn ECL-v1 6/6; tốt hơn HGB ở abalone (0.967×) và california (0.994×), hạng 1 ở hai bộ đó.
- **J2.6 so baseline:** tốt nhất theo bộ — LogReg (wdbc 0.072, diabetes), ECL-v1 (qsar), HGB (banknote 0.0310 ≈ EGC 0.0311,
  spambase 0.125 vs 0.151), EGC chỉ ở blood (= memory); wdbc EGC hạng 4 (0.184 vs LogReg 0.072, HGB 0.099). AUC cũng có trong file.
- **J2.7 thêm:** recall 0.52/0.64; số khối duy nhất 8.6/19.3; precision_steps 0.62/0.35; ECL-v1 (không memory) precision cao
  hơn EGC (0.47/0.42); EGC-path 0.33/0.28. EBM baseline bỏ (gói `interpret` không có).
- **J2.2 thêm:** no_gate ngoại suy cũng tốt hơn (−5.2 %); no_refit ngoại suy +25.9 % (SYN-MIX — bộ duy nhất có tập ngoại suy; energy +28.5 % là TRONG vùng); naive_oof trong vùng
  syn_mix +22.6 %; no_novelty tệ hơn ở 7/7 bộ; Holm p sàn 0.078 (no_refit, no_novelty).
- **J2.3 thêm:** ECL-v1 dốc hơn EGC ở SYN-MIX (−0.465 vs −0.391); ECL-v1 thắng EGC ở ADD n = 300 (0.398 vs 0.438). Thiết kế:
  SYN-MIX σ = 1; SYN-ADD d = 20, σ = 0.5 (SNR ≈ 3.4), không test ngoài vùng; gain = chênh RMSE tuyệt đối; yêu cầu cực đại nội
  tại ở cả hai bộ (đọc chặt).
- **J3.5 bảng:** d = 5: EGC 0.331→0.131, memory 0.344→0.216 (n 500→4000); egc_S thay đổi +0.167 (CI 0.12–0.21); EGC ở d = 20
  tốt hơn d = 5 tại n = 500. σ = 0.5.
- **J1.3:** EGC (có cổng) thắng đường không cổng ở MỌI σ: 0.625 vs 0.784 (σ .5), 0.792 vs 0.959 (σ 1), 1.658 vs 1.882 (σ 4).
- **J1.6:** β = 0 chứng nhận 16.8 bước vs 25.6 (β = 0.5 và 1); β = 1 ngoại suy kém nhất.
- **J2.1/J3.2:** EGC-TFM-cert trung vị +4.6 % (dev) / +5.3 % (holdout) so TFM; kernel EGC 0 bước ở 13/20 bộ dev (mọi bộ chỉ có
  regime 500, cộng jm1, miami, wine) và 2/10 holdout; bước theo bộ: houses 18.1, NATICUS 16, Amazon 10.1, churn 9.0.
  J3.2 (memory hẹp): EGC ≥ memory của chính nó 0/10 kém, 8/10 tốt (đọc ra, không phải luật khoá).
- **J2.1c thêm:** EGC-TFMc tốn trung vị 15.6× TFM (6.5–41×, 20 lần gọi TFM/unit); EGC-TFMc-cert (chỉ S) log-loss +2.4 % trung vị
  (+5.6 % TB) so TFM = giá của việc tách S/V khi không có gì được chứng nhận.
- **J3.1 cơ chế:** 187/200 lần chạy có chứng nhận nhưng chỉ 35 sai; trung vị worst_dR −0.022 (đa số chứng nhận cải thiện rủi ro
  quần thể); R_ref 0.72 vs 0.470 ở J1.2 null n2000 cùng nhiễu N(0,1) (so với heavy_tail 1.46 là sai vì nhiễu t df = 2) ⇒ nghi cặp sinh đôi làm λ LOO chọn sai, tham chiếu memory yếu đi; γ = 0; grouped
  đi tới 32 bước đường nhưng 0 chứng nhận. Thiết kế: n = 2000, t df = 2, mỗi hàng nhân đôi 1 lần, nhóm 20 ICC 0.5 jitter 0.05.
  Smoke trước chạy thật đã thấy 2/4 hợp nhất sai.
- **J3.4 thêm:** bảng đầy đủ gain_add/low/full, cap_def/v50, steps_def/v50 (val_frac 0.5 tăng bước, ví dụ airfoil 11.7 → 23.7)
  ở `results/J3.4/status.json`; 3 ca không quy được chỉ thua 0.5–1.2 %. Bộ tăng cường nhị phân ban đầu vượt đích (gain âm) —
  sửa bằng η chọn trên holdout nội bộ TRƯỚC khi khoá (bf536c2).
- **J3.3 thêm:** J1.5 7/40 và J2.6 5/40 dòng không tái lập; registry yêu cầu "2 máy" nhưng chỉ chạy 1; tiêu chí registry là
  bảng (phần B đạt), FAIL đến từ luật dòng chặt hơn của D-016; phiên bản gói khác: Kaggle numpy 2.1.3, sklearn 1.6.1,
  torch 2.11 cu130; container numpy 2.5.3, sklearn 1.10.0. Job không gate cũng có version gap chưa ai kiểm: J1.4/J1.6/J1.7
  ("-wip"), J2.2/J2.3/J2.7 ("-dirty"), J2.4 ("?", chạy cục bộ 2 lần).
- **Prototype/smoke (chỉ smoke, không phải kết quả):** TabICL batched 24.6 s vs 58.6 s gốc (3 cột nhãn, ~2.4×), sai khác
  4.2e-6 (float32), lỗi bất biến dịch 8.9e-16; EGC-TFM smoke CPU 0 bước, cách TFM 4.8e-6, refit 0.111 vs TFM 0.168, G-only
  1.83. J2.1 smoke: healthcare EGC-TFM 4637.0049 vs TFM 4637.0052; diabetes EGC-TFM clf 0.521 vs TFM clf 0.539. Smoke phân
  loại tổng hợp: đường OOF trên S giảm tới 0.433 nhưng loss V đáy 0.4765, log_e 1.88 < ngưỡng 4.79 ⇒ 0 bước (đường S lạc quan
  so với V); khối Newton cho M lớn hơn, không lợi. Profiling: EGC gốc 1.32/6.06 s (n 500/2000) → tối ưu 0.77/4.72 s, bằng bit;
  ~60 % là kiểm tra đầu vào của sklearn; bộ dựng cây riêng bị loại.
- **J3.6 (huỷ) smoke:** bộ sinh `syn_ts` cũ (‖w‖² = 1, x ~ N(0, I/N)) cho SNR mỗi mẫu = snr/100 ⇒ suy biến; đã thêm `syn_ts_gocls`
  (Var(w·x) = 1). Smoke snr 0.25, n 1000: cổng chứng nhận 0 bước (= checkpoint oracle), sai số 0.498; refit = memory 0.315;
  học sinh tối ưu Go-CLS 0.304; OLS 0.400; đường không cổng 1.75 (sai số tổng quát hoá tăng 0.50 → 1.74). Thư viện LIN tập con
  ngẫu nhiên của Phỏng đoán 4 chưa có trong `ecl/`. Đây là điểm dữ liệu duy nhất về Go-CLS/Phỏng đoán 4.

## 4. Giả thuyết H01–H24: trạng thái cuối
| H | Nội dung ngắn | Trạng thái | Bằng chứng |
|---|---|---|---|
| H01 | e-process hợp lệ anytime | **Ủng hộ** | J1.1 |
| H02 | hợp nhất sai ≤ α đầu-cuối | Ủng hộ (i.i.d.); **bác bỏ khi có bản ghi trùng** | J1.2, J3.1 |
| H03 | khối dư thừa không được chứng nhận | **Ủng hộ** | J1.2 redund 0/100 |
| H04 | EGC ≥ memory trên dữ liệu thật | Ủng hộ (J1.5 6/6; lưu ý J1.5 có version gap, 7/40 hàng không tái lập ở HEAD); thăm dò 30 bộ: 1/30 kém theo luật nhưng là nhiễu 3.7e-15 ⇒ thực chất 0/30; holdout J3.2 0/10 kém, 8/10 tốt | J1.5, J3.4 |
| H05 | bước giảm đơn điệu theo σ | **Bác bỏ** | J1.3 |
| H06 | gain cực đại ở n vừa | Lẫn lộn (luật HYPOTHESES chỉ bác bỏ khi đơn điệu: MIX có cực đại — có thể do trần 32 bước —, ADD đơn điệu); job J2.3 FAIL | J2.3 |
| H07 | β = 0.5 tốt hơn ngoại suy | **Bác bỏ** theo tiêu chí HYPOTHESES (β = 0.5 ngoại suy kém hơn); MIXED chỉ là quyết định mặc định | J1.6 |
| H08 | cổng mới lạ giúp ngoại suy | **Bác bỏ** | J1.4, J2.2 |
| H09 | EGC thu hẹp gap OOD thật | Không ủng hộ (2/4 điểm, mọi CI chứa 0), chưa bác bỏ | J2.4 |
| H10 | kernel EGC ≤ 1.1× HGB ≥ 4/6 | Không kết luận (3/6) | J1.5 |
| H11 | amnesia phân bậc | **Ủng hộ** | J1.7 |
| H12 | EGC-TFM không kém TFM, thắng ≥ 20 % | **Bác bỏ** | J2.1, J3.2 |
| H13 | gain tập trung ở bộ cấu trúc thấp chiều | Chưa kiểm: tương quan gain ~ R² cộng tính (tiêu chí đăng ký) chưa từng tính dù J3.4 có dữ liệu gain_low; H13 nói về gain EGC-TFM (≈ 0), bằng chứng định tính hiện có là của kernel EGC ⇒ không dùng được | J3.4 |
| H14 | mọi thành phần đóng góp không âm | 'Ủng hộ' theo luật nhưng **vô nghĩa**: Wilcoxon 7 bộ có p nhỏ nhất 0.0156, Holm ×5 ⇒ ≥ 0.078 > 0.05 — không biến thể nào có thể thắng; no_gate tốt hơn TB 5 % (CI loại 0) | J2.2 |
| H15 | G ổn định hơn memory giữa môi trường | Chưa kết luận (lesion gap 3/4 điểm, mọi CI chứa 0; chỉ là proxy) | J2.4 |
| H16, H17 | khối LLM | Chưa kiểm (J2.5 không chạy) | — |
| H18 | phân loại EGC ≥ memory | **Ủng hộ** (6/6; thăm dò 0/22 kém; J2.6 có version gap, 5/40 hàng không tái lập) | J2.6, J3.4 |
| H19 | khối = thành phần thật | **Bác bỏ** (0.29–0.40) | J2.7 |
| H20 | n = 20 000 < 30 phút | **Ủng hộ**; n = 50k chỉ EGC-TFM; 100k không | J2.8, J2.8x |
| H21 | độ dốc EGC ít phụ thuộc d | Job J3.5 FAIL; giả thuyết chưa kết luận (tiêu chí bác bỏ "không khác" không đạt; "nhỏ hơn memory" chỉ là ước lượng điểm, CI chồng nhau) | J3.5, J2.3 |
| H22 | không cổng tệ hơn ở SNR thấp | **Ủng hộ** | J1.3 |
| H23 | refit cải thiện | **Ủng hộ** (no_refit +10.7 %) | J2.2 |
| H24 | nút thắt = memory hấp thụ tín hiệu | Phần "max_steps không ràng buộc" (smoke) **không đúng** ở chạy đầy đủ: trần 32 bị chạm ở J2.8 kernel mọi n, J2.6 spambase, J2.3 MIX n5000, J2.4 kings_county, J3.4 NATICUS (và hazelnut/churn với val_frac 0.5); chạm trần KHÔNG chứng minh tăng max_steps sẽ giúp; tiêu chí H24 (biến thể max_steps/λ) CHƯA TỪNG chạy — J2.2 đăng ký cho H24 nhưng không có biến thể đó ⇒ H24 chưa kiểm; phần "memory yếu hơn": chưa; J3.4 cho thấy nút thắt là memory (theo hướng ngược: memory quá yếu so với TFM) | J3.4 |

## 5. J3.7 — kiểm toán tuyên bố Mục 29 (`results/J3.7/claims_audit.md`)
C1 (kiểm soát lỗi α, kể cả REDUND/đối kháng) REFUTED (J3.1); C2 (dư thừa không chứng nhận, khác residual_gain_fixed) KHÔNG
CÓ BẰNG CHỨNG (biến thể không chạy); C3 (lượng hợp nhất tự điều chỉnh) REFUTED; C4 (EGC-TFM không kém TFM) REFUTED; C5 (cổng
mới lạ cải thiện ngoại suy) REFUTED; C6 (lợi ích lớn nhất ở n vừa) REFUTED; C7 (tốc độ học thấp chiều) REFUTED ⇒ **0/7**. Nhãn của script là "REFUTED / KHÔNG ỦNG HỘ"
(gộp); theo §4: C6 ↔ H06 "lẫn lộn", C7 ↔ H21 "chưa kết luận", C1 vi phạm giả định i.i.d. (§3.1) ⇒ đọc là "không ủng hộ", không phải
bác bỏ.
Ngoài Mục 29: H18 ỦNG HỘ, H20 ỦNG HỘ; H04, H09, EGC-TFMc, Repro không. Lưu ý giới hạn của audit: H04 được ánh xạ vào kết quả
gate J1.5 (FAIL do vế HGB) dù vế H04 của J1.5 đạt 6/6 — đọc bảng §4 cho trạng thái đúng của H04.
- **Giới hạn của J3.7 (claims_audit):** C5 được gán cho J2.4, nhưng J2.4 kiểm H09 chứ không kiểm cổng mới lạ; C3 gộp cả phần
  H22 (J1.3 ủng hộ); C7 bỏ qua kết quả độ dốc J2.3; H09 bị gắn REFUTED dù theo luật của nó là "chưa bác bỏ" (2/4). Con số 0/7
  vẫn đúng theo cách tính của script, nhưng không nên đọc là 7 bác bỏ độc lập.

## 6. Tái lập (J3.3, D-016/D-017)
- Phần A (91 unit cố định `experiments/jobs/J3_3_units.json`, seed 3303; chạy trên e07 RTX, 303 s, 91/91 unit, 0 lỗi):
  J3.2 72/72 khớp, J2.1 70/72 (dev-jm1-n500-s1-k: AUC EGC 0.667335 vs 0.667338, EGC-cert 0.663509 vs 0.663498 — vượt
  1e-6 tương đối). Version gap (luật: không so công bằng được): J1.1/J1.2/J1.3 ("-wip"), J2.0/J3.1/J3.5 ("-dirty"),
  J1.5/J2.6 (code ecl/bench đã đổi). Dù vậy khớp: J1.1 7/7, J3.1 8/8, J3.5 8/8, J1.5 33/40 (31/40 so với rows đã công bố — xem dưới), J2.6 35/40; không khớp:
  J1.2 0/8, J1.3 0/32, J2.0 0/4.
- **Hai lỗi của bộ so sánh `J3_3._cmp/_key` (kiểm toán vòng 4, đã tính lại):** (1) J2.0 0/4 chỉ do trường thời gian
  `refit_predict_time`, `tfm_time` (SKIP chỉ bỏ khoá đuôi `_s`) — mọi đầu ra số tái lập trong 1e-3 ⇒ J2.0 thực chất 4/4;
  (2) J1.3: `_key` thiếu trường `k` nên 24 hàng lesion (k = 0, T/2, T) khớp nhầm hàng gốc ⇒ "0/32" do lesion_damage; chỉ 8 hàng
  chính là so sánh thật: 8/8 lệch RMSE, n_certified_steps lệch 2/8 (nhiễu D-004 áp cho 8 hàng này). J1.2: khác biệt chỉ ở
  R_ref (3.7e-5–4.3e-4 tương đối; redund 1.7e-4/4.3e-4) và n_path, số bước chứng nhận khớp hết. J1.5: script báo 7/40 (5 HGB, 1 ECL-v1, 1 EGC) nhưng `_orig_rows` lấy hàng gốc theo thứ tự thư mục nên shard Kaggle không dùng
  `J1.5-s1of2` đứng trước `local` ⇒ 15/40 hàng so nhầm nguồn; so với `results/J1.5/rows.jsonl` đã công bố: 31/40, lệch 9 = 7 HGB, 1 ECL-v1,
  1 EGC (concrete split1 31 vs 32 bước, RMSE 5.143 vs 5.272); HGB abalone split 0/4 chạy lại khớp đúng hàng shard Kaggle (sklearn 1.6.1)
  ⇒ xác nhận trực tiếp nguyên nhân phiên bản sklearn; J2.6 5/40: toàn HGB — bản gốc chạy cục bộ sklearn 1.10.0, chạy lại Kaggle sklearn 1.6.1 ⇒ khác
  HGB nhiều khả năng do phiên bản sklearn. Bài học: kiểm bộ so sánh tái lập trên một lần chạy lại giống hệt trước khi tin.
- **Đã có J1.2 sạch với mặc định hiện tại:** `results/confirm/J1.2_D004` (commit 78a7cbe, R_ref 0.47) — dùng làm mốc so J3.1
  (0.72 vs 0.47, không nhiễu D-004) và làm baseline tái lập J1.2.
- **Nhiễu cấu hình:** J3.3 chạy lại ở HEAD với mặc định hiện tại (novelty_gate = false, hash f3ea541fbf42) trong khi J1.2/J1.3
  gốc chạy với b883d7921697 (novelty_gate = true) và J3.3 không lưu cfg ⇒ J1.2 0/8, J1.3 0/32 KHÔNG chỉ do trôi code. Mọi lần
  chạy lại để đóng version gap phải ghim mặc định cũ. Version gap ngoài các job gate (J1.4, J1.6 — nền của D-004/D-005; J2.2;
  J2.4 code_sha "?") cũng phải vào kế hoạch chạy lại.
- Phần B (`ops/repro_tables.py`, clone sạch HEAD, chạy lại merge): 21/21 bảng giống hệt.
- Bài học: luôn commit trước khi chạy (code_sha sạch); kernel nhánh CPU có thể nhạy ~1e-6 (giả thuyết BLAS/threads — chưa kiểm; jm1 chạy lại trên host 48 CPU, gốc trên 4 vCPU) ⇒ dung sai 1e-6 quá chặt
  cho AUC kernel; T4 vs RTX có thể lệch số TFM (lý do D-017 ghi phần cứng).

## 7. Suy luận xuyên suốt (để định hướng)
1. **Phân tách được hai câu hỏi**: (i) cơ chế chứng nhận có an toàn không — có (trừ trùng lặp); (ii) có làm mô hình tốt hơn
   SOTA không — không, vì memory yếu và vì TFM để lại phần dư không học được.
2. **Căng thẳng trung tâm (giả thuyết, chưa kiểm — HB2)**: giá trị của G ~ phần cấu trúc thấp chiều memory *chưa* nắm; memory mạnh
   có thể nắm gần hết ⇒ G ≈ 0 (đúng với TFM ở n cố định; tương quan thăm dò ρ = 0.67–0.74 trên kernel J3.4, n trộn; có phản ví dụ airfoil/Fiat/miami). Gợi ý EGC có giá
   trị nhất ở chế độ memory rẻ/yếu: d lớn n nhỏ (J3.5, CI chồng nhau), cấu trúc cộng tính (J2.3 — nhưng ECL-v1 không memory cũng dốc như vậy).
3. **Cổng có thể quá bảo thủ** (giả thuyết yếu: no_gate −5 % TB ở J2.2, CI bootstrap cụm 7 bộ loại 0 nhưng do energy/airfoil kéo, Holm p = 0.47; ở J1.3 cổng thắng không-cổng ở mọi σ) — nhưng no_gate mất bảo đảm; đường hướng D19 (switching
   tiền định) và I17 (hợp nhất từng phần) là chỗ thử.
4. **Refit có giá trị đo được** (no_refit +10.7 %); cross-fit trung thực có tín hiệu (naive_oof +47.6 % ngoại suy) nhưng chỉ 1 bộ tổng hợp × 3 split.
5. **Giải thích (G = quy luật) yếu**: đúng feature, sai thành phần, không ổn định ⇒ không bán EGC như công cụ khám phá.
6. **Chi phí**: kernel chính xác không mở rộng quá 20k; EGC-TFM 8–44× TFM ⇒ memory mới phải tuyến tính + xấp xỉ hạng thấp.
7. **Luật thống kê**: CI bootstrap percentile trên rất ít ô (`bench/stats.py:23–30`) thổi phồng sai số loại I — mô phỏng không có hiệu
   ứng: 25 % ở 3 ô, 13 % ở 6, 11 % ở 9 (danh nghĩa 5 %; kiểm toán vòng 5, đã chạy lại); 3 ô cùng dấu luôn "có ý nghĩa". Kỳ vọng do may
   rủi ở J2.1c ≈ 2.4 (dev) / 1.5 (holdout), quan sát 4 và 5; chênh lệch bị gắn nhãn 5e-10–2.5e-8. 7/17 bộ kernel "kém có ý nghĩa" ở G2
   chỉ có 3 ô (kết luận G2 không đổi). ⇒ giao thức sau: số ô tối thiểu + kiểm định dấu/hoán vị, thêm margin tối thiểu.

## 7b. Lý thuyết ↔ bằng chứng (`docs/plan/THEORETICAL_ANALYSIS.md`)
| Kết quả lý thuyết | Bằng chứng thực nghiệm |
|---|---|
| Định lý 1–5 (hợp lệ e-process: một chứng nhận, path, baseline, fresh, reuse) | J1.1 PASS (null ≤ α, power 0.9945) |
| Định lý 6 (cổng trên hệ kép) + Hệ quả 2 (không tệ hơn memory, chỉ cho mô hình fit trên S) | J1.2 PASS; J1.5/J2.6 6/6; thăm dò 0/30 kém thực chất (1/30 theo luật là nhiễu 3.7e-15) — lưu ý số so sánh là bản refit, vốn KHÔNG có bảo đảm |
| Mệnh đề 10 (dư thừa không được chứng nhận) | J1.2 redund 0/100 ✓; J2.0/J2.1c: memory TFM ⇒ 0 bước (dư thừa xấp xỉ) |
| Mệnh đề 11 (cổng mới lạ) | hợp lệ nhưng không có ích thực nghiệm (J1.4, J2.2) |
| Mệnh đề 5 (số mẫu để chứng nhận ~ 4.26 s²/μ² (log 1/a* + 3)) | [PHÁC THẢO] phù hợp với 0 bước ở n nhỏ (J2.3 n = 300; nhiều bộ TabArena n = 500) — chưa ước lượng s²/μ², chưa tính cỡ mẫu ⇒ không phải giải thích định lượng |
| Mệnh đề 9 (giảm tốc độ nhờ hợp nhất, phác thảo) | chưa kết luận: EGC dốc hơn memory (J2.3) nhưng ECL-v1 không memory cũng dốc như vậy; J3.5 ước lượng điểm, CI chồng nhau |
| Mệnh đề 12 (lợi ích triệt tiêu ở hai đầu; (b) memory nhất quán ⇒ gain → 0) | (b) phù hợp (không chứng minh) với memory TFM: 0 bước ở J2.0/J2.1c, rất ít bước ở J2.1/J3.2 ở n cố định — không cho thấy R(u⁰)→R*; gốc lý thuyết của mâu thuẫn trung tâm hướng (b); (a) cực đại nội tại chỉ thấy ở SYN-MIX (J2.3) |
| Mệnh đề 6 (khối nhiễu không được chứng nhận, nhưng chứng nhận ở mức đoạn ⇒ "đi nhờ") | J2.7 precision thành phần thấp (0.29–0.40) dù theo feature cao |
| Mệnh đề 7 (witness = gradient hàm; RWK) | chưa kiểm — nền cho M3/RFM ở hướng (b) |
| Mệnh đề 8 (cross-fit trung thực; OOF ngây thơ thiên lệch) | J2.2 naive_oof: ngoại suy +47.6 % (1 bộ tổng hợp, 3 split; trong vùng CI chứa 0) |
| Hệ quả 1 (cải thiện an toàn so với f0) | không áp dụng cho refit; refit tốt hơn S-only (no_refit +10.7 %) nhưng không có bảo đảm |
| Nhiệm vụ lý thuyết còn mở | T-1 (bản hữu hạn mẫu của Mệnh đề 5, Mục 31 của plan); Mệnh đề 9, 12(a) còn là phác thảo |

### 7c. Lý thuyết bổ sung (`THEORETICAL_ANALYSIS.md`, chuyển từ §13.3)
- Mệnh đề 4(a): số bước chấp nhận A ≤ 0.10·n_V — CHỈ cho giao thức fresh, không cho đường mặc định/chế độ baseline. Mệnh đề 5
  [PHÁC THẢO trong tài liệu lý thuyết]: hợp lệ anytime tốn ~4× cỡ mẫu so với z-test cố định ⇒ phù hợp (chưa định lượng) với
  "cổng có thể quá bảo thủ". Mệnh đề 9: cây SHAPE cố định 16 lá không đạt tốc độ — số lá phải tăng theo n. Kernel ridge có
  W·1 ≠ 1 ⇒ CONST không dư thừa chính xác. Không khả định (§16.7). Phỏng đoán 1–4 (4 chưa kiểm vì J3.6 huỷ). Nhiệm vụ lý
  thuyết T-1, T-2, T-3 (§31).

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

## 8b. Kế hoạch chưa chạy, kích hoạt backlog, dự đoán của plan (chuyển từ §13.4)
- Chưa chạy: stress test §26 (2 % ngoại lai ×10, 200 feature nhiễu, n = 150, feature hằng/trùng, y gần hằng); độ nhạy α ∈ {0.01,
  0.2}, val_frac 0.25, ngưỡng quen 2 %/10 %; J2.2 residual_gain_fixed; J1.1 median_stopping_time; J2.4 TableShift;
  `tests/test_invariants.py` (§19.4 mục 1–8; invariant 2, 3, 4, 6 chưa có test — "28 test" KHÔNG phủ hết invariant).
- Kích hoạt backlog (§28): đã đủ điều kiện D21 (memory kernel nút thắt), D23 (LIBRARY); D20 KHÔNG đạt trigger gốc ("H10 refute" — H10 không kết luận),
  chỉ được ưu tiên qua fail_action G1c (13/20 bộ 0 bước); D17 KHÔNG đạt trigger ("H09 refute hoặc H15 support" — H09 chưa bác bỏ,
  H15 chưa kết luận); không đủ D24, D27 (cần H19 ủng hộ), D18 (J2.8 đạt nhưng J2.8x cho thấy kernel đặc không khả thi > 20k). D30–D32 và hướng
  đột phá B1–B3 ở §28 (B1, B3 chưa kích hoạt).
- Plan đã dự đoán (§27): "memory quá yếu", "memory quá mạnh → giá trị chuyển sang giải thích", "refit đảo chiều → báo S-only";
  Phát hiện 4 của prototype (u⁰ yếu ở n nhỏ); danh sách "Những gì KHÔNG tuyên bố" §29; Phụ lục B: đường không cổng trên null
  trung vị 14.5 bước.

## 9. Công việc tiếp theo (thứ tự đề xuất)
1. Chủ dự án chọn (a)/(b)/(c). Nếu (b): duyệt `docs/DIRECTION_B_STRONGER_MEMORY.md`, ghi D-019 (D-018 đã dùng cho errata), khoá giao thức.
2. Sửa trùng lặp S/V + job J3.1 mới (bộ sinh hiện tại không i.i.d.: cặp sinh đôi); quyết định định nghĩa "duplicates".
3. Đóng version gap: chạy lại J1.1–J1.4, J1.6, J1.7 (ghim mặc định cũ b883d7921697), J1.5, J2.0, J2.2, J2.3, J2.4, J2.6, J2.7, J3.1, J3.5 trên code đã commit; sửa `J3_3._cmp` (bỏ trường *_time) và `_key` (thêm `k`) trước; chạy lại J3.3 (nới dung sai kernel
   AUC hoặc cố định threads — quyết TRƯỚC khi chạy).
4. Đóng băng holdout mới (holdout J3.2 đã bị đọc).
5. Quyết blocker cũ: giấy phép TabPFN-2.5; định nghĩa precision J2.7 (chặt hay theo feature); (ngưỡng G1d tuyệt đối/tương đối: đã giải quyết bởi D-013 — vế chi phí FAIL dù dùng ngưỡng nào).
6. Hướng (b): JB0 → JB-V → JB1 → JB2 → JB3–JB5.
7. Việc rẻ làm ngay (không cần GPU, không đổi giao thức đã khoá): tính tương quan H13 (gain ~ R² cộng tính) từ dữ liệu J3.4;
   tính tương quan HB2 trên dữ liệu đã có (memory gap vs gain_low, CÙNG n) như phân tích thăm dò; D26 kiểm toán SOTA bằng e-values.
8. Trước khi khoá JB0: định nghĩa luật chi phí cùng phần cứng (trần "≤ 10× TFM" của HB1 có lẽ không đạt với kernel: ≈ 24× ở 5k,
   ≈ 745× ở 20k, khác phần cứng); đo memory gap và gain_low ở cùng n (J3.4 trộn n).
9. Chạy lại version gap phải ghim mặc định cũ (b883d7921697 cho J1.1–J1.4, J1.6, J1.7) và gồm cả J1.4, J1.6, J2.2, J2.4 (§6).
10. Việc plan chưa làm (§8b): stress test §26, độ nhạy α/val_frac/ngưỡng quen, `tests/test_invariants.py` cho invariant 2, 3, 4,
    6; thêm margin tuyệt đối vào luật "có ý nghĩa"; tách S/V theo nhóm trùng.
11. Dọn: kernel J3.3 dư trên e02 (`ecg-*`, chỉ khi chắc chắn không còn cần); tác vụ theo giờ đang TẮT (bật lại hoặc xoá theo ý
    chủ dự án); nhánh `claude/egc-stronger-memory` vs nhánh làm việc.

## 9b. Chủ dự án: chỉ thị, câu hỏi chưa trả lời (chuyển từ §13.6)
- **Nhánh git:** làm việc `claude/compassionate-einstein-ll3414` (cả 2 repo); nhánh chuyển giao `claude/egc-stronger-memory`
  (theo yêu cầu "update lên 1 nhánh chat, đặt tên theo hướng nghiên cứu hiện tại").
- Lịch sử: "Hãy suy nghĩ mọi phương án … xong trong vòng 7 tiếng"; 17:11 ngày 11-12 "Tạm dừng chạy" (sau câu hỏi G1d) rồi "vậy
  chạy hết đi" (không kernel nào bị huỷ); "đồng ý" ở D-013 được hiểu là đồng ý THỦ TỤC, không phải chấp nhận EGC-TFM làm chính.
- **Câu hỏi chưa bao giờ được trả lời** (đã lỗi thời: kịch bản C — J2.1 chạy đủ, GPU thực ~20 phút; ngưỡng G1d — D-013; EGC-TFM làm
  phép so sánh chính — cả hai nhánh FAIL): kịch bản C (thu gọn J2.1); ngưỡng G1d tuyệt đối hay tương đối; có chấp nhận EGC-TFM là
  phép so sánh chính không; định nghĩa duplicates; precision J2.7; giấy phép TabPFN-2.5 (đã đọc: chỉ phi thương mại, đầu ra
  cũng giới hạn phi thương mại, không dành cho người tiêu dùng theo BGB §13, trọng số có thể bị khoá trên HF).
- Lý do EGC-TFMc: khuyến nghị của J3.4 ("phân loại cần memory = bộ phân loại TFM gốc") ⇒ D-016.

## 10. Vận hành (để chạy tiếp)
- Lệnh: `python ops/make_plan.py` (sinh `ops/plan.json`), `python ops/kq.py loop ops/plan.json` (nền, `run_in_background`,
  timeout 7 200 000 ms; bị giết ở giới hạn 2 h nền ⇒ khởi động lại), `python ops/kq.py status`, `python ops/merge.py <job>`,
  `python ops/repro_tables.py`, `python ops/claims_audit.py`. Dừng loop: `touch $SCRATCH/kqwork/stop`.
- State bền: `$SCRATCH/kqwork/` (state.json, events.log); bản ẩn danh `ops/state_anon.json`. Kiểm loop sống:
  `ps -eo pid,etime,cmd | grep "[k]q.py loop" | grep -v "bash -c"` (`pgrep -f` tự khớp chính lệnh chờ).
- Tài khoản (chỉ alias trong repo; token ở `$SCRATCH/secrets/accounts.tsv`, chmod 600, cột user/token/kinds/role):
  e01, e02 CPU+T4 (ngoại lệ chủ dự án 2026-12-12; e01/e02 xin RTX nhiều lần chỉ nhận máy CPU — NO_GPU); e03 RTX (nhận RTX đều đặn trong ngày 11-12 nhưng ngày 12-12 J3.3 trên e03 đẩy 5 lần (05:14, 05:50, 06:25, 07:01, 08:02): 3 lần huỷ ở timeout cũ 35 phút, 1 lần ở 60 phút, lần cuối bị thay bằng cuộc đua D-017; trung vị chờ 17.9 phút trước đó chỉ tính lần thành công, bỏ các lần timeout ⇒ đánh giá thấp thời gian chờ; e03 đang bị đánh dấu cpu_bad = true) (dự
  phòng); e04–e07 thêm 2026-12-12 (CPU+GPU, có kernel `v17-*` của dự án khác — không đụng). Kết quả probe: e02 T4 — lần 1 (07:38) huỷ sau ~60 phút, lần 2 (08:39) cấp trong ~1 phút, DONE 08:40;
  e03 RTX DONE; probe RTX của chính e07 (07:12, 08:13) cũng KHÔNG được cấp và bị DROP như e04–e06; chỉ kernel đua J3.3 trên e07
  (08:55) được RTX trong 54 s; e01 T4 không được cấp. Không rõ nguyên nhân cấp phát (giả thuyết "RTX khan theo giờ" chưa kiểm).
- Luật: 2 GPU + 5 CPU/tài khoản, lấp e01 trước; Q_TIMEOUT RTX/T4 60 phút, CPU 25 phút (`cpu_bad`); chỉ huỷ kernel `ecg-*`
  chắc chắn QUEUED (bản J3.3 dư trên e02 đang RUNNING được để tự kết thúc, kết quả không dùng).
- Lịch tự động: tác vụ theo giờ "ECG auto-resume hourly" bị TẮT (09:17 ngày 12-12), KHÔNG xoá (bật lại được); tác vụ send_later đã xoá.
- Kernel J3.3 dư trên e02 (T4) đã RUNNING khi dừng loop: không huỷ (luật), không tải kết quả; kiểm `kaggle kernels status` nếu cần dọn.
- Kết quả mới phải ghi vào `knowledge/findings/{positive,negative}_findings/egc_v2.md` (quy ước knowledge/).
- Script ≤ 900 KB ⇒ dữ liệu lớn qua dataset @ASSETS (ref thật chỉ ở `kqwork/assets_ref.txt`; đã có bản chứa 12 npz OpenML).
- Ước lượng thời gian job dư nhiều (J3.3 ước 1.08 h, chạy 5.5 phút) ⇒ đừng dựa est_s để hứa thời điểm.
- Trước MỖI commit: `git grep --cached -nE "KGAT_[A-Za-z0-9]{6}|<tên tài khoản thật>"` phải rỗng (tên lấy từ cột 1 file secrets).
- Thống kê hàng đợi (ledger `ops/state_anon.json`, 42 lần đẩy có trạng thái cuối = 33 DONE + 9 ERROR; tổng job ghi 71 lần đẩy, 29 không có trạng thái cuối — huỷ/timeout/drop): RTX e03 trung vị 17.9 phút (tối đa 20), RTX e07 0.9 phút,
  CPU e02 0.8 phút, CPU e01 3.2 phút. e01/e02 xin RTX nhiều lần chỉ nhận máy CPU (NO_GPU, QL-A51) ⇒ TIER-COOL ⇒ đổi sang T4.
- Probe: `experiments/jobs/J0_CPU.py`, `J0_GPU.py` (in phiên bản gói, GPU, image) — chạy trước khi dùng một tài khoản mới.
- Chỉ thị thường trực của chủ dự án (giữ cho phiên sau): tiết kiệm token/ngữ cảnh; lỗi môi trường/tài khoản báo ngay
  (PushNotification); hết hạn mức thì tự chạy tiếp khi reset; chạy xong thì tự dừng; GPU = RTX PRO 6000 (T4 chỉ e01/e02);
  hỏi trước khi đổi hướng/mở PR/xoá dữ liệu/viết lại lịch sử.
- Kiến thức kế thừa từ repo Quantization-AI- (nhiệm vụ gốc): `knowledge/` (quy tắc tối ưu T1–T10, quy tắc vận hành,
  kinh nghiệm lỗi/tốt, findings V9–V17, mẫu biểu); ánh xạ bài học → cơ chế: `docs/OPS_PLAYBOOK.md`.
- Bài học vận hành đầy đủ: `docs/OPS_PLAYBOOK.md`; kinh nghiệm kế thừa: `knowledge/` (tra ID bằng grep).

### 10b. Vận hành bổ sung (chuyển từ §13.5)
- **Chi phí thực tế vs ước lượng:** tổng wall các shard ≈ 10.7 h; J2.1 nhánh TFM 2 shard × ~265 s (~9 phút RTX), J3.2 2 × ~342 s
  (~11 phút); nhánh kernel J2.1k 3 × ~34 phút, J3.2k 3 × ~43 phút; J2.8x 2.7 h; J3.4 532 s; J2.1c 393 s; J2.2 2 × 8–9 phút;
  J3.1 2 × 22–26 phút. EXECUTION_PLAN.yaml/RESEARCH_MASTER_PLAN ước ≈ 85 CPU-h + 65 GPU-h (cộng ước lượng từng job trong REGISTRY ≈ 57.5 CPU-h + 63 GPU-h; J2.1 ≈ 40 GPU-h, J3.2 ≈ 20) và PLAN_7H dựa vào đó để kết luận "thiếu
  GPU ~3 h" — thực tế GPU ≈ 20 phút ⇒ ước lượng registry dư hàng trăm lần.
- **Máy:** Kaggle CPU: py3.13, numpy 2.1.3, sklearn 1.6.1, torch 2.11 cpu, không tabicl/tabpfn, 32 GB, 4 CPU. Host RTX: 95 GB GPU,
  48 CPU, 185 GB RAM, torch 2.11 cu130. Container: 4 vCPU, 15 GB; tabpfn lỗi import với sklearn 1.10 (`is_pandas_df`) ⇒ venv
  sklearn < 1.8, tabpfn 10.3.0, tabicl 2.2.1.
- **Sự cố:** hàng đợi CPU trên tài khoản RTX kẹt — e03 4 kernel CPU bị huỷ 16:46–16:50 (QUEUED > 25 phút), e01 1 ⇒ cpu_bad, mọi
  CPU dồn qua e02 (cờ e01/e02 reset 07:35 ngày 12-12). Timeout RTX 35 phút làm J2.1c đẩy 3 lần, J3.3 4–5 lần (mỗi lần mất chỗ)
  ⇒ chủ dự án nâng 60 phút (OPS_PLAYBOOK dòng 14 đã cập nhật). Probe RTX e04–e07 và T4 e01 không bao giờ được cấp (e07 chỉ được RTX cho kernel đua J3.3). Giới
  hạn sử dụng 5 h (18:09–21:30 ngày 11-12) chặn tự khôi phục: loop chết 19:42 (giới hạn nền 2 h), bật lại 22:09 — không mất
  job nhưng là rủi ro. PUSHFAIL ×2: ref dataset phải "{owner}/{slug}"; "@ASSETS" bị loop cũ đẩy nguyên văn ("Dataset must be
  specified"). Script kernel 994 KB vượt chặn 900 KB (QL-A33 tái diễn) ⇒ chỉ đóng gói dữ liệu của chính job. Trần 2 phiên GPU
  chạm ở e03. scipy arff không đọc thuộc tính STRING ⇒ dùng liac-arff. Baseline Memory của J1.5 ban đầu dùng familiarity = True
  (đã sửa). Mẫu unit J3.3 đóng băng thành JSON vì results/raw không được đóng gói. Entry J2.2gpu TODO cũ trong state (vô hại).
  Bản J3.3 gốc bị đẩy lên e02 lúc 09:02:53Z, SAU khi e07 xong (09:01:47Z) — chạy thừa, chính là kernel còn RUNNING.
- **Cờ plan:** `nomerge`, `drop`, `rtx_verified`, `spec`, `acc`; `gate_decisions.json` `run_dependants` (giữ job phụ thuộc theo
  fail_action) tách khỏi `proceed` (chủ dự án chấp nhận); file cũng có J1.5/D-009. Đổi plan.json tự nạp lại; đổi code kq.py
  phải stop → chờ thoát → bật lại.
- **Tăng tốc đã đề xuất:** 3–4 tiến trình/GPU (TabICL nhỏ, card 95 GB); chia shard theo chi phí GPU đo được; J3.2 chạy song song
  J2.1 (spec); dùng 48 CPU của phiên RTX cho job CPU; tuỳ chọn `threads` của runner (6 worker × 8 BLAS thread). J2.8: workers = 1,
  threads = 4 cho thời gian sạch (~16 GB); Kaggle CPU chậm hơn cục bộ ~2–3×.
- **Kernel dự án khác:** lúc đầu e01 có 2–4 CPU + 1 GPU (qsa-cpu-*, qlab-diag-*), e03 có 2 CPU; e04–e07 có v17-*. Không đụng.
- Bài học vận hành cũng được ghi vào `knowledge/experience_faults/ecg_egc_v2_ops.md`.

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

### 11b. Bản đồ file bổ sung (chuyển từ §13.7)
`experiments/prelim/` (code prototype + kết quả Phụ lục B), `bench/tabarena.py`, `bench/tabarena_manifest.json`,
`experiments/jobs/common.py`, `J0_*.py`, `J3_6.py`, `docs/plan/EXPERIMENT_DEPENDENCY_GRAPH.*`; `results/raw/J1.5/J1.5-s1of2` là shard
Kaggle không dùng (bản cục bộ phủ 30 unit, D-009). Scratchpad (không bền, không trong repo): smoke/, clf_smoke.py, prof.py, j24.log.

## 12. Hạn chế đã biết (ghi rõ để không bị hiểu sai)
- Nhị phân EGC-TFM (D-012) không có hệ 0 bước = TFM gốc ⇒ so sánh G2/G3 phần TFM nhị phân bất lợi từ thiết kế.
- G1d diff dùng ngưỡng tuyệt đối 1e-4 (california thang 1e5) — giữ luật, báo như đã chạy.
- J3.4 và các đọc H04/H18 trên TabArena là thăm dò sau khi thấy dữ liệu.
- TabPFN-2.5 chưa dùng (giấy phép); CatBoost chỉ khi có trong image.
- Holdout J3.2 đã bị đọc ⇒ không dùng lại làm xác nhận.
- **J3.4 trộn cỡ mẫu:** capture/steps dùng n = min(2000, pool), cột gap lấy từ J2.1 (n = 500 ở bộ nhỏ); airfoil 0 bước ở J2.1
  nhưng 11.7 ở J3.4.
- **J2.5 vốn sẽ không chạy:** REGISTRY ghi "chỉ chạy nếu G2 PASS", G2 FAIL.

---------------------------------------------------------------------------------------------------------------------

## 13. Lịch sử kiểm toán tài liệu (3 vòng độc lập, 2026-12-12)
Bảng đổi số mục khi tổ chức lại: 13.1 → §3.9, 13.2 → §1b, 13.3 → §7c, 13.4 → §8b, 13.5 → §10b, 13.6 → §9b, 13.7 → §11b,
14 → §13 (này). Các tham chiếu "§13 A6/A10" ở trên chỉ tới nhãn trong danh sách A của vòng 1–2 bên dưới; nội dung đã sửa tại chỗ.
- Vòng 1–2 (hội thoại + repo/scratchpad): Các câu sai đã được sửa tại chỗ ở trên (A1 G1d 4/7; A2 california CPU/GPU; A3 J3.4 nhiễu 1e-15; A4–A5 J2.1c; A6 EGC-TFM có
bước; A7 jm1; A8 H07; A9 H06; A10 H14 vô nghĩa; A11 duplicates không i.i.d.; A12 J2.4/H15 CI chứa 0; A13 trần max_steps;
A14 gap theo n chỉ đúng dev; A15 MEM-LOGIT; A16 nhãn G3; A17 manifest; A18 backlog D16–D32; A19 e03; A20 chi phí JB0).
- Vòng 3: Đã sửa tại chỗ (§0, §2, §2b, §3.3–3.6, §4, §6, §7, §7b, §10, §13): "EGC-TFM tốt 1/20" là healthcare (nhiễu 1.2e-7), không phải
Food_Delivery; chi phí J2.0 CPU vs RTX; J2.1c "trừ credit_card"; R_ref J3.1 so với J1.2 null 0.470; số lần đẩy J3.3 trên e03;
probe e07/e02; OPS_PLAYBOOK đã cập nhật; houses ≈ California housing; nguồn ước lượng 85 CPU-h + 65 GPU-h; no_refit energy là
trong vùng; D17/D20 chưa đạt trigger; Mệnh đề 4(a) chỉ cho giao thức fresh, Mệnh đề 5 là phác thảo; J3.4 cũng vào G3 theo
REGISTRY; H04 thuộc nhóm được ủng hộ; J2.1 70/72 là 2 hàng không khớp. Các khẳng định quá mức đã hạ thành giả thuyết: "chỗ cho G
tỉ lệ nghịch" (HB2, chưa kiểm), H13, H21, H24, naive_oof/beta0, "cổng quá bảo thủ", Mệnh đề 12(b), "RTX khan theo giờ", "EGC
học nhanh hơn memory" (do thư viện khối), Mệnh đề 5 "giải thích 0 bước". DECISIONS thêm D-018 (errata D-005, D-013).

Các bổ sung của vòng 3 đã được đặt vào đúng mục: giới hạn J3.7 → §5; J3.4 trộn n, J2.5 → §12; H13, trần chi phí HB1, ghim
mặc định cũ → §9 (mục 7–9) và §6. Nguyên văn danh sách bổ sung vòng 3:
- **H13:** tiêu chí đăng ký (tương quan gain với R² cộng tính) chưa từng tính dù J3.4 có dữ liệu — việc rẻ, làm được ngay.
- **HB1 trần chi phí "≤ 10× TFM":** kernel memory-only vs TFM đã ≈ 24× (5k) và ≈ 745× (20k) ở J2.8, khác phần cứng ⇒ cần luật
  chi phí cùng phần cứng trước khi khoá JB0 (DIRECTION_B §8).
- **Chạy lại version gap phải ghim mặc định cũ** (§6) và gồm cả J1.4, J1.6, J2.2, J2.4.
- Không có kiểm toán nào khẳng định danh sách này đã đầy đủ; mỗi vòng kiểm toán độc lập đều tìm thêm lỗi.
- **Giới hạn của J3.7 (claims_audit):** C5 được gán cho J2.4, nhưng J2.4 kiểm H09 chứ không kiểm cổng mới lạ; C3 gộp cả phần
  H22 (J1.3 ủng hộ); C7 bỏ qua kết quả độ dốc J2.3; H09 bị gắn REFUTED dù theo luật của nó là "chưa bác bỏ" (2/4). Con số 0/7
  vẫn đúng theo cách tính của script, nhưng không nên đọc là 7 bác bỏ độc lập.
- **J3.4 trộn cỡ mẫu:** capture/steps dùng n = min(2000, pool), cột gap lấy từ J2.1 (n = 500 ở bộ nhỏ); airfoil 0 bước ở J2.1
  nhưng 11.7 ở J3.4.
- **J2.5 vốn sẽ không chạy:** REGISTRY ghi "chỉ chạy nếu G2 PASS", G2 FAIL.

Tài liệu này được tổ chức lại (2026-12-12) để các phần bổ sung nằm đúng chủ đề; không dòng nội dung nào bị xoá (đã kiểm bằng
script so từng dòng với bản trước).

## 14. Bổ sung sau kiểm toán vòng 4 (2026-12-12; đã tự tính lại các mục chính trên dữ liệu gốc)
Đã sửa tại chỗ: J2.0 "0/4" và J1.3 "0/32" là lỗi bộ so sánh (§6); J1.5/J2.6 hàng không tái lập chủ yếu là HGB (§6, §4); J2.4
kings_county EGC ngoại suy tuyệt đối tốt hơn (§3.5); C1/C6/C7 trong J3.7 là "không ủng hộ" (§5); 745× (không phải 770×); ledger 42 =
lần đẩy có trạng thái cuối; câu hỏi chủ dự án đã lỗi thời (§9b); J3.7 là G3 FAIL (§2); D-001 thực tế (§2c); H09/H10/H21 trong
chỉ mục (§3.0); "không bao giờ tệ hơn" → "không tệ hơn có ý nghĩa"; tương quan HB2 thăm dò (§3.6); CLAUDE.md/OPS_PLAYBOOK không còn
hướng dẫn bật lại loop.

Bổ sung khác:
- **Plan đã phân loại trùng lặp:** RESEARCH_MASTER_PLAN §26 có stress test "Trùng hàng giữa S và V: phát hiện rò rỉ"; §27 dòng "Vi
  phạm hợp lệ … trùng hàng → Dừng; sửa" là phản ứng đăng ký trước cho J3.1 ⇒ liên quan trực tiếp câu hỏi "duplicates i.i.d.?".
- **Plan §27 đọc G1b:** "Cổng đo 'power' chứ không đo 'khả năng dự đoán'" — giải thích 17.6 bước ở σ = 1 > 14.4 ở σ = 0.5.
- **Mệnh đề 5, mục "Áp dụng cho EGC":** "bộ nhớ càng mạnh thì |Δ| càng nhỏ và càng khó chứng nhận" — dự đoán lý thuyết trực
  tiếp nhất của HB2.
- **Prototype bị đảo ở chạy đầy đủ:** Phát hiện 1, 2, 5 của master plan (cổng mới lạ J1.4; β = 0.5 ngoại suy 1.005 → 0.864 không
  giữ ở J1.6; max_steps không ràng buộc) bị đảo; Phát hiện 3, 4, 6 giữ ⇒ bằng chứng smoke 1–3 seed không đáng tin.
- **Ngoại lệ spec-gate:** ngoài J3.2, nhánh TFM của J2.1/J3.2 chạy spec trên G1d (FAIL) và được giữ làm phụ qua D-013 dù D-003
  chỉ nhận spec khi gate PASS; J2.0, J2.2, J2.3, J2.8 spec trên G1c (FAIL) được giữ qua D-009.
- **Nhỏ:** smoke chi phí trước telescoping (D-007) 46× (35 cột); "Tạm dừng chạy" của chủ dự án thực tế dừng J2.4 cục bộ (commit
  a6714ee); J3.2 credit-g: EGC-TFM nhị phân tốt nhất theo ước lượng điểm (0.5187 vs TFM 0.5229, không có ý nghĩa).
- **Chỉ thị chủ dự án (thường trực):** đẩy mọi cập nhật lên CẢ HAI nhánh `claude/compassionate-einstein-ll3414` và
  `claude/egc-stronger-memory`.
- **Khẳng định đã hạ mức:** "phần dư TFM không học được / MEMORY-OPTIMAL" là tương đối với bộ học tăng cường của J3.4 ở
  n ≤ 2000, không phải sự thật chung; "nút thắt là chất lượng F, không phải cổng": phân rã total = memory_part + consolidation_part
  của J3.4 KHÔNG phải đồng nhất thức (hai phần tính trên nền khác nhau: Amazon total 0.123 vs 0.163 − 0.030 = 0.133; polish 0.785 vs
  1.129 − 0.130 = 0.999) và cũng không phải kiểm định nhân quả, và chi phí của cổng vẫn thấy được (J2.2 no_gate −5 %, churn
  V-SIZE); DIRECTION_B "G có giá trị nhất khi memory yếu" (J3.5 không có nhánh ECL-v1; J2.3 cho thấy ECL-v1 dốc như vậy).
- §5/§12 và §13 lặp lại một số mục cố ý; nếu sửa, sửa cả hai.

## 15. Bổ sung sau kiểm toán vòng 5 (2026-12-12; các mục chính đã tự chạy lại: J1.5 31/40, mô phỏng bootstrap, phân rã J3.4)
Đã sửa tại chỗ: J1.5 31/40 (§6); luật bootstrap (§7 mục 7); J3.4 nhãn phụ (§3.6) và phân rã không phải đồng nhất thức; J2.8x 100k
(§3.9); danh sách version gap thêm J1.7, mặc định cũ thêm J1.1/J1.2; J1.7 σ = 4 tầm thường; J2.7 precision feature; R_ref J1.2.

**Lỗi code trong reducer/bộ so sánh (chưa sửa code — chỉ ghi nhận; sửa trước khi chạy lại):**
- `J3_3.py:121–124` `orig.setdefault` theo thứ tự thư mục raw ⇒ có thể so với shard không dùng (J1.5). Cùng file `_cmp` (trường
  *_time), `_key` (thiếu `k`) — §6; `_version` (106–117) chỉ diff ecl/bench/common.py, bỏ qua module job (J2_1.py đổi giữa
  9a4c1e2321 và HEAD nhưng J2.1 báo "same").
- `bench/stats.py:23–30` `boot_ci` percentile ít ô (dùng ở J2_1.py:262–264, J2_1c.py:83–85, J3.4 thăm dò, J1.5/J2.6/J2.4): sai số
  loại I 25 %/13 %/11 % ở 3/6/9 ô. Bootstrap độ dốc J2.3/J3.5 chỉ trên 5 seed cũng chống bảo thủ.
- `J3_4.py:250–259` thứ tự gán nhãn phụ (MEMORY-OPTIMAL/NO-LOW-DIM theo bộ dò HGB trước khi xét capture của EGC).
- `J2_7.py:44–46` LIN → LIN0 và luôn tính đúng feature (FAIL không đổi).
- `J1_7.py:23–25` "phẳng ở σ cao" thoả trống (T = 0).
- Trung vị J2.1/J3.2 trong bảng tính từ điểm trung bình theo bộ, không từ chênh lệch cặp theo ô mà luật kiểm.

**Thiếu sót khác:**
- `tests/test_memory_tfm.py` (kiểm TabICL batched ≡ stock, 1e-5) được nhắc trong docstring `ecl/memory_tfm.py` và OPS_PLAYBOOK
  nhưng KHÔNG tồn tại (không có trong lịch sử git); test TFM dùng fake monkeypatch ⇒ đường batched TabICL chỉ có smoke prototype
  (4.2e-6). Việc cần làm: viết test này.
- J2.1c: 2/4 unit |ΔAUC| > 1e-6, gồm cực đại 3.4e-3 (polish n2000 s1), có 0 bước ⇒ "0 bước ⇒ refit = TFM gốc" (D-016) chỉ đúng tới
  nhiễu float GPU; AUC nhạy với hoà ở mức đó.
- J3.3 luồng BLAS: bản gốc nhánh kernel 4 thread/4 vCPU, J3.3 8 thread/host 48 CPU (plan.json) — ủng hộ cụ thể giả thuyết
  BLAS/threads cho jm1, nhưng J3.2 kernel vẫn 72/72 dưới cùng thay đổi.
- Trung vị hàng đợi dựa trên mẫu rất nhỏ: e07 RTX n = 1, e01 CPU n = 1, e03 RTX n = 9.
- Ý tưởng plan liên quan chưa nhắc: **I19** (cấu trúc ngoại suy / bộ nhớ nội suy) — nền trực tiếp cho Q-B′ và hai đọc dương về
  ngoại suy (J1.4 EGC tốt hơn HGB/ECL-v1 ~10 %; J2.4 RMSE OOD tuyệt đối ≤ memory 4/4); **I43** (trần nhiễu — liên quan
  MEMORY-OPTIMAL); **I03** (hiệu chỉnh prior TFM có chứng nhận — thực chất đã được J2.1/J2.1c trả lời).

**Khẳng định hạ mức:** H09 "chưa bác bỏ" dùng chuẩn lỏng hơn H04 "thực chất 0/30": hai "thắng" của J2.4 không đáng kể (brazilian
0.18 %, health_insurance 4.5e-4 với 0.3 bước) — lọc nhiễu như H04 thì 0–1/4, đạt luật bác bỏ (≤ 1/4) ⇒ H09 nên đọc "gần như bác bỏ
theo gap; dương theo RMSE OOD tuyệt đối". Các sửa cho giao thức hướng (b): `docs/DIRECTION_B_STRONGER_MEMORY.md` §9.

## Tiếp nối: research_v1 (12–13/12/2026)
Gói kế hoạch mới `ECG_Research_Handoff_V1.1` được triển khai trong `research_v1/`. Chuyển giao đầy đủ: `research_v1/HANDOFF_RV1.md`.
