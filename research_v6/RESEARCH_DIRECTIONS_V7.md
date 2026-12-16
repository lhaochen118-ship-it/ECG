# Hướng nghiên cứu V7 — từ SABER đến chứng nhận cập nhật mô hình chịu được dịch chuyển (2026-12-16)

Tài liệu này là đề xuất cho lần chạy tiếp theo. Mọi khẳng định đều dựa trên một trong ba nguồn: (i) chứng minh viết ra tại đây, (ii) số liệu V6 đã khoá (W1–W3), hoặc (iii) chẩn đoán hậu nghiệm D1/D2 (`diagnostics/README.md`). D1/D2 chỉ dùng 8 task development và không thay đổi luật nào. Kết quả V6 vẫn giữ nguyên như đã báo cáo.

---

## 0. Chẩn đoán: SABER thất bại ở đâu, và tại sao

V6 có ba thất bại. Mỗi thất bại có một nguyên nhân riêng; một cách sửa chung sẽ không trúng cả ba.

| Hiện tượng (số liệu) | Nguyên nhân đã kiểm chứng | Hệ quả cho V7 |
|---|---|---|
| W3: L_w=.25 → 0/100 chứng nhận; L_w=0 → temporal 40/40 | **Cận Grüss quá lỏng.** κ_G = B(Γ−1)/2 dùng **biên độ xấu nhất B** của D, trong khi độ lệch thật phụ thuộc **phân phối** của D. D1: κ_G lớn hơn cận sắc 15–200× (bike: 17,500 so với 1,160) | §1 — thay Grüss bằng **cận expectile sắc** |
| W3 IID: kể cả L_w=0 thì gần như 0 chứng nhận | **SNR thấp.** sd(D)/μ(D) ≈ 9–30 (Huber ≈ bình phương vì δ lớn), và α bị chia 16 phần. D1: L<0 ngay cả khi κ=0 | §3 — ứng viên mạnh hơn (menu), hiệu quả CS, giảm phương sai |
| Retrain thắng SABER trên mọi task | Patch dư trên S yếu hơn mô hình huấn luyện lại; nhưng retrain ngây thơ **thường có hại** (D2: 34/55 ứng viên không chứng nhận có hại trên T) | §2 — đổi vai: SABER thành **lớp an toàn cho retrain** |
| S1-06 drift .8 → 100% FC; bike S vs T AUC=1.000 | Dịch chuyển có điều kiện P(y\|x), hoặc support rời nhau, **không nhận diện được** từ dữ liệu không nhãn | §4 — định lý bất khả; chỉ hai chế độ hợp lệ |

---

## 1. Hướng X (cốt lõi lý thuyết): Chứng nhận expectile — cận sắc thay cho Grüss

### 1.1 Định lý X1 (cận sắc dưới tỉ lệ mật độ bị chặn = expectile)
Cho D ∈ [−B, B] có phân phối P (nguồn, tức phân phối của V trong một bin). Lớp target:

  𝒲_Γ = { w ≥ 0 : E_P w = 1, ess sup w ≤ Γ · ess inf w },   Γ ≥ 1,

trong đó w = dP_T/dP là tỉ lệ **trên toàn bộ (x, y)** trong bin. Lớp này chứa cả covariate shift lẫn concept shift có tỉ lệ bị chặn. Khi đó

  inf_{w ∈ 𝒲_Γ} E_P[w D] = e_Γ(P),

với e_Γ là nghiệm duy nhất của ψ(θ) := E[(D−θ)_+] − Γ·E[(θ−D)_+] = 0. Đây là **expectile mức 1/(1+Γ)** của D.

**Chứng minh.**
- (≥) Lấy w ∈ 𝒲_Γ có miền giá trị [c, Γc] và đặt e = e_Γ. Ta có
  E[w(D−e)] = E[w(D−e)_+] − E[w(e−D)_+] ≥ c·E[(D−e)_+] − Γc·E[(e−D)_+] = c·ψ(e) = 0.
  Vì E w = 1 nên E[wD] ≥ e.
- (≤) Chọn w* ∝ Γ trên {D<e} và ∝ 1 trên {D>e} (chia tuỳ ý trên {D=e}), rồi chuẩn hoá. Khi đó E[w*(D−e)] ∝ ψ(e) = 0, nên E[w*D] = e. ∎
- Đối chiếu số: LP trực tiếp và nghiệm expectile trùng nhau tới 1e-15. Lưới hai mức của D1 sai khác < 1.4e-4·sd.

**Hệ quả X1a (trội Grüss).** Lớp x-only của T1 (log w là L_w-Lipschitz trên bin, nên Γ_j = e^{L_w h_j}) nằm trong 𝒲_{Γ_j}. Bất đẳng thức Grüss chỉ dùng miền giá trị, nên cũng đúng trên 𝒲_Γ. Do đó μ − κ_G ≤ e_Γ ≤ μ: **cận expectile không bao giờ yếu hơn SABER**, và nó sắc trên lớp joint.

**Hệ quả X1b (dạng gần đúng, hữu ích để hiểu).** Khi Γ = 1+ε với ε nhỏ:
  e_Γ ≈ μ − (ε/2)·E|D − μ|.
Penalty tỉ lệ với **độ lệch tuyệt đối trung bình** của D, không phải với B. Trên dữ liệu thật E|D−μ| ≪ B, nên bound chặt hơn 10–100×. Chứng minh: lấy đạo hàm ẩn của ψ theo Γ tại Γ=1, được de/dΓ = −E[(μ−D)_+]/1 = −E|D−μ|/2.

**Hệ quả X1c (concept shift).** Vì w được phép phụ thuộc y, X1 chứng nhận chống **mọi** dịch chuyển (covariate, label, concept) có tỉ lệ joint ≤ Γ trong bin. S1-06 không còn là "ngoài định lý"; nó tương ứng với một Γ cụ thể và có thể đo được.

**Biến thể χ² (dịch chuyển trung bình thay vì cực trị).** Với ràng buộc E(w−1)² ≤ ρ (bỏ qua w ≥ 0):
  inf E[wD] = μ − √ρ·sd(D)   (Cauchy–Schwarz, sắc).
Dưới 𝒲_Γ, Bhatia–Davis cho Var(w) ≤ (Γ−1)²/(4Γ), suy ra κ_CS = (Γ−1)/(2√Γ)·sd(D). D1 xác nhận κ_CS nằm giữa κ_G và κ_MSM.

### 1.2 Định lý X2 (e-process cho expectile → CS một phía, anytime-valid)
Với mỗi θ, đặt Z_i(θ) = (D_i−θ)_+ − Γ(θ−D_i)_+. Z_i(θ) bị chặn trong [−Γ(B+θ), B−θ] và không tăng theo θ.
- Dưới H_θ: e_Γ ≤ θ, ta có E[Z_i(θ) | 𝓕_{i−1}] ≤ 0. Vì vậy K_n(θ) = ∏_i (1 + λ_i Z_i(θ)/(Γ(B+θ))), với λ_i ∈ [0,1) khả đoán, là supermartingale không âm.
- Theo Ville, P(∃n: K_n(θ) ≥ 1/α) ≤ α. Vì Z không tăng theo θ, tập bác bỏ là một khoảng (−∞, L_n). Nghịch đảo bằng bisection, đúng như `lower_cs_batch` hiện tại, chỉ thay (D−θ) bằng Z(θ).
- **Đây là thay đổi tối thiểu trong code.** Γ=1 trả lại đúng CS trung bình của SABER.
- Không cần union bound cho κ: một e-process chứng nhận thẳng E_T[D] ≥ L_n trên mọi T ∈ 𝒲_Γ.
- Prior art cần kiểm (không claim mới): (a) dạng đối ngẫu của expectile — Delbaen (2013), Bellini–Klar–Müller–Rosazza Gianin (2014); (b) cận sắc MSM — Tan (2006), Dorn & Guo (2022); (c) kiểm định tuần tự cho functional elicitable, có expectile — Casgrain, Larsson & Ziegel (2022/23). **Đóng góp mới khả dĩ** là ghép ba thứ trên thành một chứng nhận cập nhật mô hình chịu được dịch chuyển joint, cộng với mô hình đầy đủ ở §1.3–§2. Phải qua audit C0-06 trước khi viết claim.

### 1.3 Định lý X3 (bán kính phá vỡ — đầu ra thay cho quyết định nhị phân)
Γ*(n) = sup{Γ : L_n(Γ) > 0}, với L_n(Γ) là cận dưới của X2. L_n(Γ) không tăng theo Γ, nên Γ* tìm được bằng bisection.
- Khẳng định: với xác suất ≥ 1−α, **đồng thời với mọi Γ** (tập 𝒲_Γ lồng nhau), E_T[D] > 0 với mọi T ∈ 𝒲_Γ khi Γ < Γ*.
- Chứng minh: phép tính sai cùng một sự kiện. Cách an toàn nhất là dùng lưới Γ hữu hạn, chia α đều hoặc theo e-value trung bình. Đơn điệu theo Γ không tự động cho tính đồng thời, nên cần ghi lưới vào protocol.
- Ý nghĩa: không bắt người dùng chọn L_w, một giả định không kiểm chứng được (D1: ước lượng Γ bằng classifier cho Γ̂=3–10 khi shift thật bằng 0). Báo cáo "cập nhật an toàn trừ khi target lệch quá Γ*". Đây là ngôn ngữ của sensitivity analysis trong suy luận nhân quả.
- D1 (plug-in): bike Γ* = 1.27 (Grüss) → **23.7** (expectile).

### 1.4 Dự đoán phản chứng được (đăng ký trước khi chạy)
- P-X1: W2 S1-04 tiltalt (L_w ∈ {.25,.5}): power ≥ .5, trong khi FC trên tiltnull/beyond ≤ α+δ+.01. SABER V6: power 0.
- P-X2: W3 R3-02 (E3b, Γ_j = e^{.25 h_j}, cùng L_w đã đăng ký): chứng nhận ≥ 8/10 seed trên bike **và** wind. SABER V6: 0/20.
- P-X3: W3 IID: chứng nhận vẫn ≈ 0. Nếu đúng, điều này **xác nhận** chẩn đoán rằng nút thắt ở IID là SNR, không phải κ.

---

## 2. Hướng M (giá trị thực dụng): Lớp chứng nhận cho retrain — Certified Model Menu (CMM)

### 2.1 Bài toán
- Có một mô hình đang chạy F. Có menu ứng viên 𝒞 = {c_1..c_K}, **xây chỉ từ H+S**: SABER patch, retrain, recency retrain, tuned, …
- Có nhãn V từ cửa sổ triển khai (chế độ A, §4). Mục tiêu: triển khai ĉ sao cho P(R_T(ĉ) > R_T(F)) ≤ α (không gây hại), và gain càng lớn càng tốt.

### 2.2 Thủ tục và định lý M1
- Mỗi ứng viên được viết thành residual bị clip: c̃_k = F + clip(c_k − F, ±M_k), với M_k = quantile .995 của |c_k − F| trên S (không dùng V).
  - Khi đó D_k = ℓ(y,F) − ℓ(y,c̃_k) ∈ [−δM_k, δM_k] (T3).
- Chạy K e-process (X2, Γ=1 ở chế độ A; Γ>1 ở chế độ B), mỗi cái ở mức α/K.
- Chọn ĉ = argmax_k L_k trong số các ứng viên có L_k > 0; nếu không có thì giữ F.
- **M1:** với xác suất ≥ 1−α, ứng viên được chọn có E_T[D_ĉ] ≥ L_ĉ > 0, **bất kể quy tắc chọn**.
  - Chứng minh: sự kiện các CS phủ đồng thời có xác suất ≥ 1−α (Bonferroni + Ville). Trên sự kiện đó, mọi ứng viên có L_k>0 đều tốt. ∎
  - Phần anytime cho phép dừng sớm khi đã chứng nhận, tức tiết kiệm nhãn.

### 2.3 Bằng chứng khả thi (D2, 27 unit dev, hậu nghiệm)
- Ứng viên được chứng nhận: 38/93; trong số đó **chỉ 1/38 có hại**. Unit có hại thuộc E3 (V trước T), đúng chỗ giả định V~T bị vi phạm.
- **Không chứng nhận mà có hại: 34/55.** Retrain ngây thơ thường gây hại:
  - recent_only_S trên IID: 15/15 có hại.
  - retrain_HS trên bike: 6/6 có hại.
- Temporal: triển khai 12/12 unit, lấy được **68–100% gain của oracle**.
- IID: chỉ triển khai 1/15 unit, dù retrain_HS tốt thật ở 14/15 → cần §3.

### 2.4 Mở rộng có cơ sở
- **Phân bổ α phân tầng (thay I-13).** Theo thứ tự cố định: thử ứng viên global trước ở α/2; nếu bác bỏ được thì phần α/2 còn lại đi tiếp cho từng bin hoặc scale (fixed-sequence / graphical e-testing). Không mất power ở ứng viên mạnh nhất.
- **e-process theo khối (I-05).** E3b chọn khối ngẫu nhiên, nên V và T **hoán đổi được ở mức khối theo thiết kế**. Dùng giá trị trung bình của khối làm một quan sát → hợp lệ dưới phụ thuộc trong khối, không cần i.i.d. (T4 hiện chưa phủ trường hợp này).
- **Ghép X + M (chế độ B, không có nhãn target).** Mỗi ứng viên báo Γ*_k. Chọn ứng viên có gain cao trong số các ứng viên có Γ*_k ≥ Γ_0, với Γ_0 do người dùng hoặc miền ứng dụng đặt.

---

## 3. Hướng E (hiệu quả thống kê cho IID): vượt nút thắt SNR

Số mẫu cần để chứng nhận gain μ với độ lệch chuẩn σ ở mức α/K:
- Không anytime: n ≳ (z_{α/K} + z_β)² σ²/μ².
- Anytime có thêm hệ số ~log log n.

D1/D2: σ/μ ≈ 9–30 ⇒ n ≈ 10³–10⁴ cho mỗi kiểm định. Có ba đòn bẩy độc lập:
1. **E1 — kiểm toán hiệu quả CS (rẻ, làm trước).** Trên cùng các dòng D đã lưu, so sánh:
   - mixture λ-grid hiện tại;
   - predictable plug-in EB (Waudby-Smith & Ramdas 2023);
   - hedged CS;
   - LCB t-test cố định n (tham chiếu, không anytime).
   Nếu λ-grid tốn > 1.5× số nhãn so với PrPl thì thay.
2. **E2 — biến kiểm soát / PPI có kiểm soát.** Ở chế độ A, U_T không nhãn và V cùng phân phối. Chọn g(x) ≈ E[D|x], học trên S. Khi đó
   E_T D = E_{U_T}[g] + E_V[D − g(X)].
   - Cận dưới = LCB(Ê_{U_T} g, dùng α/2) + LCB(E_V[D−g], dùng α/2).
   - Lợi khi Var(D−g) ≪ Var(D), tức phần giữa-x của D lớn. Patch cục bộ có lợi ở vài vùng là trường hợp điển hình.
   - Tính hợp lệ: hai CS độc lập + union bound. g chỉ phụ thuộc S nên không rò rỉ.
3. **E3 — đo chứng nhận bằng đúng metric nhưng với δ nhỏ hơn?** KHÔNG, bài học V4-E1: loss chứng nhận phải trùng metric. Thay vào đó, đề xuất một **metric quyết định được đăng ký trước** (Huber với δ cố định theo miền ứng dụng), không lấy δ = 1.345·MAD rồi để đuôi nặng tự quyết.

---

## 4. Định lý bất khả và hai chế độ hợp lệ (đóng khung lại toàn bộ dự án)

**Định lý N1 (không nhận diện được).** Giả sử dữ liệu quan sát được gồm (X,Y) từ nguồn, ở bất kỳ cỡ mẫu nào, và X từ target. Gọi Δ_T = E_T[ℓ(Y,F) − ℓ(Y,c)]. Mọi quy tắc quyết định có P_T(chứng nhận và Δ_T ≤ 0) ≤ α trên **mọi** P_T(y|x) đều có power ≤ α tại mọi alternative.
- Chứng minh: với mỗi T có Δ_T > 0, dựng T′ có cùng P_T(x) và P_{T′}(y|x) = điểm khối tại F(x). Khi đó ℓ(Y,F) = 0 ≤ ℓ(Y,c), nên Δ_{T′} ≤ 0 (null). Dữ liệu quan sát (nhãn nguồn + X của target) có cùng phân phối dưới T và T′, nên xác suất chứng nhận bằng nhau. Vì vậy power(T) = P_{T′}(chứng nhận) ≤ α. ∎
- S1-06 (drift .8 → 100% FC) là minh chứng thực nghiệm. Bike S vs T có AUC = 1.000 (D1), nên tỉ lệ covariate không bị chặn; mọi giả định kiểu L_w trên toàn x đều sai về mặt logic với dữ liệu có chỉ mục thời gian.

**⇒ Chỉ có hai chế độ có nghĩa:**
- **Chế độ A — hợp lệ theo thiết kế.** V được lấy ngẫu nhiên (theo khối) từ cửa sổ triển khai, nên hoán đổi được với T. Không cần giả định dịch chuyển. Dùng X2 với Γ=1, CMM và block e-process. (E3b thuộc chế độ này, nên L_w=0 là **đúng theo thiết kế**, không phải "lạc quan".)
- **Chế độ B — sensitivity analysis.** Không có nhãn target. Chỉ có thể báo Γ* (X3), không thể khẳng định "an toàn" mà không có giả định từ bên ngoài.
- E3 (V trước T) không thuộc chế độ nào. Phải thêm một **probe** nhãn nhỏ từ T (sentinel, I-09) để chuyển sang chế độ A.

---

## 5. Kế hoạch thực thi V7 (chạy đồng loạt; khoá protocol trước mỗi wave)

| Wave | Nội dung | Test chính / PASS (đăng ký trước) |
|---|---|---|
| V7-W0 | Audit prior art X1–X3 (Delbaen, Bellini, Dorn–Guo, Casgrain–Larsson–Ziegel) + luật gate có kiểm soát đa kiểm định (I-07) | Ma trận novelty; luật gate = CP gộp + Holm/Bonferroni theo design |
| V7-W1 | Tính đúng: X1 (LP = expectile, 1e4 phân phối ngẫu nhiên), X2 (FC anytime ≤ α trên 6 họ phân phối ở biên 𝒲_Γ, gồm w* cực trị), X3 (bao phủ đồng thời trên lưới Γ), M1 (phủ đồng thời K CS) | 0 vi phạm; CP trên của FC ≤ α+.01 |
| V7-W2 | Replay W2 với SABER-X: S1-04/05/06 (diễn giải drift bằng Γ), S1-10/14 (giữ power), so với SABER V6 và WLTT | P-X1; FC trên mọi null ≤ α+δ+.01 (CP gộp + Bonferroni) |
| V7-W3 | Replay W3 (cùng seed): SABER-X (P-X2, P-X3); CMM (chế độ A: E3b + IID; E3 + sentinel probe 100 nhãn); E1 kiểm toán CS; E2 biến kiểm soát | CMM: tỉ lệ có hại ≤ α (CP), lấy ≥ 50% gain oracle trên temporal, triển khai ≥ 30% unit IID sau E1/E2 |
| V7-W4 | Xác nhận trên 4 task untouched (superconductivity, physiochemical_protein, grid_stability, cpu_activity) + ≥ 2 cặp temporal mới | Chỉ chạy nếu gate W2/W3 PASS. Claim: CMM an toàn và có lợi so với retrain ngây thơ có nguy cơ gây hại |

Chi phí ước tính:
- W1/W2 cục bộ khoảng 4 giờ, vì chỉ đổi biến trong CS.
- W3 khoảng 5 giờ. Có thể tái dùng các split và các fit F/candidate bằng cache theo split_hash.

---

## 6. Những gì KHÔNG nên làm (có bằng chứng)
- **I-04: ước lượng L_w/Γ từ độ trải logit của classifier.** D1 cho thấy AUC=.50 mà Γ̂ vẫn bằng 3–10: hàm kiểu sup của tỉ lệ mật độ không ước lượng được bằng plug-in. → Thay bằng X3 (báo Γ*).
- **I-11: phân bổ nhãn thích nghi.** S1-16 cho thấy không có lợi.
- **I-01/I-02: tinh chỉnh κ kiểu Grüss.** X1 sắc hơn và trội Grüss; mọi biến thể Grüss đều bị X1 làm lỗi thời.
- **Tiếp tục so SABER patch với retrain như hai đối thủ.** D2 cho thấy chúng **bổ sung** nhau: retrain cho gain, chứng nhận cho an toàn → CMM.
