# ALGORITHM SPECIFICATION — EGC v2.0

*Trích Mục 14, 15, 17, 18, 19 của Research Master Plan V2.0 (cùng nguồn, đánh số giữ nguyên).*


# 14. Proposed Machine Learning Algorithm

## 14.1 Problem formulation (đặc tả 10.1)

- **Dữ liệu.** $\mathcal D=\{(x_i,y_i)\}_{i=1}^n$ i.i.d. từ $P$ chưa biết trên $\mathcal X\times\mathcal Y$, với $\mathcal X\subseteq(\mathbb R\cup\{\text{NaN}\})^d$.
- **Bài toán.** Hồi quy dạng bảng (đã cài đặt). Phân loại nhị phân được đặc tả ở 15.8 (chưa cài). Đa lớp, ảnh, văn bản, chuỗi thời gian nằm ngoài phạm vi v2.0.
- **Đầu ra.** Gồm ba thành phần:
  - (i) predictor hệ kép $u(x)=G(x)+F\big(x;\,X_{\rm ctx},\,y_{\rm ctx}-G(X_{\rm ctx})\big)$;
  - (ii) lõi tri thức tường minh $G$, là danh sách khối có ý nghĩa;
  - (iii) chứng nhận: các đoạn hợp nhất được chứng nhận, e-value và số mẫu V đã dùng.
- **Giả định.**
  - (A1) i.i.d.; dữ liệu test từ cùng $P$ cho các bảo đảm. Cổng mới lạ là thiết kế cho ngoại suy, không có bảo đảm dưới dịch chuyển.
  - (A2) Loss chứng nhận Lipschitz theo $u$.
  - (A3) Phép chia S/V ngẫu nhiên, độc lập với dữ liệu, thực hiện trước mọi bước.
  - (A4) Mọi thành phần của F (siêu tham số kernel, ngưỡng quen thuộc, hoặc TFM tiền huấn luyện) chỉ phụ thuộc S và nguồn ngẫu nhiên nội bộ, không phụ thuộc V.
- **Mục tiêu.** Population risk $R(u)=\mathbb E_P\,\ell(Y,u(X))$ thấp, *với ràng buộc*: xác suất có ít nhất một bước hợp nhất được chứng nhận mà không cải thiện hệ kép ít nhất γ là ≤ α.
- **Hệ quả của ràng buộc.** Với xác suất ≥ 1−α, hệ đầu ra không tệ hơn hệ chỉ-bộ-nhớ cùng loại.
- **Giới hạn cần vượt qua:** P1–P3 (Mục 5).

## 14.2 Core learning principle (đặc tả 10.2)

> **Nguyên lý hợp nhất có cổng bằng chứng.** Tri thức tồn tại ở hai dạng: *ký ức* (ngữ cảnh + bộ nhớ in-context/phi tham số) và *quy luật* (khối cấu trúc tường minh). Một quy luật $h$ chỉ được chuyển từ dạng ký ức sang dạng quy luật nếu một e-process hợp lệ, tính trên dữ liệu chưa dùng, bác bỏ $H_0$: *"hệ kép sau khi hợp nhất $h$, với bộ nhớ thích nghi lại trên phần dư mới, không tốt hơn hệ hiện tại ít nhất γ"*. Ngoài vùng quen thuộc của ngữ cảnh, bộ nhớ rút lui; chỉ quy luật đã được chứng nhận được dùng để ngoại suy.

Các thành phần của nguyên lý, theo đặc tả 10.2:

- **Cơ chế học.** Hệ nhanh "học" tức thời bằng cách đặt dữ liệu vào ngữ cảnh. Hệ chậm học theo bước rời rạc, và mỗi bước phải được chứng nhận.
- **Trích xuất thông tin.** Đại lượng then chốt là $\Delta(x)$, thay đổi của dự đoán hệ kép khi một khối được hợp nhất. Với bộ nhớ tuyến tính, $\Delta=h-W h(X_{\rm ctx})$. Vì vậy chỉ phần của $h$ mà bộ nhớ chưa nắm được mới có giá trị.
- **Biểu diễn và cập nhật tri thức.** G là tổng các khối có clip. F không có tham số học trên dữ liệu đích; trạng thái của F là ngữ cảnh $(X_{\rm ctx},\,y_{\rm ctx}-G)$.
- **Suy luận.** $u(x)=G(x)+s(x)\,[\text{đóng góp của bộ nhớ}]$, trong đó $s(x)\in[0,1]$ là độ quen thuộc.
- **Khác biệt bản chất.** Thuật toán hiện tại chọn một vị trí trên phổ ghi nhớ ↔ quy luật trước khi thấy dữ liệu. EGC để *bằng chứng* quyết định vị trí đó cho từng quy luật.

## 14.3 Luồng xử lý

```
 D ──(chia ngẫu nhiên cố định)──► S (60%)                                      V (40%)
                                   │                                             │
 HỆ NHANH F (chỉ S)                │                                             │
   F_S : bộ nhớ trên ngữ cảnh S (kernel ridge | TabPFN | TabICL), ngưỡng quen    │
         thuộc q05 từ S; W_VS = F_S tại V, W_SS = F_S tại S                      │
   F^(k): bộ nhớ trên fold-train của S (cho cross-fitting trung thực)            │
                                   │                                             │
 PROPOSAL ENGINE (chỉ S)           ▼                                             │
   G ← median(y_S); lặp t = 1..T_max:                                            │
     với mỗi khối c: fit trên phần dư Huber của G (fold-train)                   │
        Δ_c = h_c(te) − W^(k) h_c(tr)     (thay đổi hệ kép, OOF)                 │
        η*  = argmin_η Σ ℓ(y, u_joint + η Δ_c) ;  D_joint, D_G                   │
        điểm = SNR( (1−β) D_joint + β D_G ),  yêu cầu mean(D_joint) > γ          │
     chọn khối tốt nhất → G ← G + η* h ; ghi Δ trên S và V                       │
   đường cong OOF hệ kép C_t ; T = argmin C_t                                    │
                                   │                                             │
 CERTIFICATION ENGINE (ECL, chỉ V) ▼                                             │
   tham chiếu: u_V^0 = f0 + W_VS (y_S − f0)     (hệ chỉ-bộ-nhớ)          ◄───────┘
   checkpoint c: u_V^c = u_V^0 + clip(Σ_{s≤c} Δ_s(V), ±M)
   baseline mode: Bonferroni trên checkpoint hình học; chọn c chứng nhận có V-loss nhỏ nhất
                                   │
 ĐẦU RA: G_cert, F_S, chứng nhận   ▼   refit: phát lại cấu trúc trên S∪V, ngữ cảnh mới (không chứng nhận)
```

# 15. Complete Mathematical Formulation

## 15.1 Ký hiệu (bổ sung cho bảng ký hiệu V1)

| Ký hiệu | Ý nghĩa | Mặc định |
|:--|:--|:--|
| $F(x;\,X_{\rm ctx},r)$ | Bộ nhớ: dự đoán phần dư $r$ tại $x$ từ ngữ cảnh | kernel ridge RBF |
| $k(x,x')$ | Kernel RBF trên đặc trưng chuẩn hóa bằng thống kê của S | $\exp(-\gamma_k\|z-z'\|^2)$ |
| $\gamma_k$ | Bề rộng kernel | $1/\mathrm{median}\|z_i-z_j\|^2$ (mẫu con 500 điểm của S) |
| $\lambda$ | Ridge của bộ nhớ | LOO dạng đóng trên $\{10^{-3},10^{-2},10^{-1},1,10\}$ |
| $W(x)$ | Hàng trọng số: $k(x,X_{\rm ctx})(K+\lambda I)^{-1}$ | — |
| $s(x)$ | Độ quen thuộc: $\min\big(1,\ \bar k(x)/q_{05}\big)$, với $\bar k(x)=\frac1{n_{\rm ctx}}\sum_jk(x,x_j)$ | $q_{05}$ = quantile 5% của $\bar k$ trên ngữ cảnh |
| $G$ | Hệ chậm: $f_0+\sum_t\eta_t\,\mathrm{clip}(h_t,\pm H_t)$ | $f_0=\mathrm{median}(y_S)$ |
| $u$ | Dự đoán hệ kép | $G+s\cdot W(y_{\rm ctx}-G(X_{\rm ctx}))$ |
| $\Delta_t(x)$ | Thay đổi hệ kép do bước $t$ | xem 15.3 |
| $\beta$ | Trọng số gain "G đứng riêng" khi xếp hạng | 0.5 |
| $T_{\max}$ | Số bước tối đa của đường S | 32 |

Các ký hiệu $S,V,\alpha,\gamma,\ell,L_\ell,K,\eta,H,M,B,\Lambda$ giữ nguyên như V1. Loss mặc định là Huber với $\delta=1.345\cdot1.4826\cdot\mathrm{MAD}(y_S)$.

## 15.2 Hệ nhanh: bộ nhớ kernel có cổng mới lạ

Ngữ cảnh $(X_{\rm ctx},r)$ với $X_{\rm ctx}=X_S$ (hoặc fold-train của S khi cross-fitting). Ký hiệu $Z$ là đặc trưng chuẩn hóa bằng trung bình và độ lệch chuẩn của ngữ cảnh, với NaN → 0. Đặt $K_{ij}=k(z_i,z_j)$, phân rã $K=Q\Lambda_KQ^\top$ và
$$\lambda=\arg\min_{\lambda\in\{10^{-3},\dots,10\}}\frac1{n}\sum_i\Big(\frac{r_i-[H_\lambda r]_i}{1-[H_\lambda]_{ii}}\Big)^2,\quad H_\lambda=K(K+\lambda I)^{-1}\quad(\text{LOO dạng đóng}).$$

**Dự đoán bộ nhớ:**
$$F(x;X_{\rm ctx},r)=s(x)\,k(x,X_{\rm ctx})(K+\lambda I)^{-1}r=:W(x)\,r .$$

**Cổng mới lạ.** $s(x)=\min\big(1,\bar k(x)/q_{05}\big)$. Với mọi điểm có mật độ ngữ cảnh ít nhất bằng quantile 5% của chính ngữ cảnh, $s=1$ và bộ nhớ không đổi. Ngoài vùng, $s\to0$ nên $u\to G$. Ngưỡng chỉ dùng S (A4).

**Bộ nhớ TFM (kế hoạch đầy đủ).** $F(x;X_{\rm ctx},r)=\mathrm{TFM}(x\mid\{(x_j,r_j)\})$, tức là gọi TFM hồi quy với nhãn là phần dư. Không cần tuyến tính. Cổng mới lạ dùng phương sai dự đoán của TFM hoặc $\bar k$ trên embedding.

## 15.3 Thay đổi hệ kép khi hợp nhất

Cho hệ hiện tại $(G,F)$ và ứng viên $h$ (đã clip) với bước $\eta$. Hệ mới là $(G+\eta h,\ F)$, với bộ nhớ đặt trên phần dư mới:
$$u_{\rm new}(x)-u(x)=\eta h(x)+F\big(x;X_{\rm ctx},y-G-\eta h\big)-F\big(x;X_{\rm ctx},y-G\big).$$
Với bộ nhớ tuyến tính theo nhãn (kernel ridge, kNN, mọi smoother tuyến tính):
$$\boxed{\ \Delta(x)=\eta\big(h(x)-W(x)\,h(X_{\rm ctx})\big)\ }$$
Với TFM, dùng công thức tổng quát (hai lần gọi in-context).

*Diễn giải.* Nếu bộ nhớ tái tạo được $h$ trên ngữ cảnh ($W h(X_{\rm ctx})\approx h(x)$) thì $\Delta\approx0$: hợp nhất không thay đổi dự đoán và không tạo bằng chứng. Đó là cơ chế khử trùng lặp (Mệnh đề 10).

## 15.4 Proposal engine trên hệ kép (chỉ S)

Chia S thành $K$ fold $\{(I^{tr}_k,I^{te}_k)\}$. Mỗi fold có:

- bộ nhớ riêng $W^{(k)}=W(\cdot\,;X_{I^{tr}_k})$, tính tại $X_{I^{te}_k}$;
- hai trạng thái hệ chậm $G^{(k)}_{tr}$ và $G^{(k)}_{te}$, đều chỉ fit trên $I^{tr}_k$.

Dự đoán OOF của hệ kép là
$$\tilde u_i=G^{(k)}_{te,i}+\big[W^{(k)}(y_{tr}-G^{(k)}_{tr})\big]_i,\qquad i\in I^{te}_k .$$
Tại bước $t$, với mỗi ứng viên $c$ trong thư viện (CONST, LIN, SHAPE(j), PAIR(j,k), như V1 §15.3):
$$h^{(k)}_c=\mathrm{Fit}_c\big(X_{I^{tr}_k},\ \mathrm{clip}(y-G^{(k)}_{tr},\pm\delta)\big),\quad H^{(k)}_c=q_{0.995}|h^{(k)}_c(X_{I^{tr}_k})|,$$
$$\delta^{(k)}_{c,i}=\mathrm{clip}(h^{(k)}_c(x_i))-\big[W^{(k)}\mathrm{clip}(h^{(k)}_c(X_{I^{tr}_k}))\big]_i,\qquad i\in I^{te}_k,$$
$$\eta^*_c=\arg\min_{\eta\in[0,1]}\sum_{i\in S}\ell(y_i,\tilde u_i+\eta\delta_{c,i}),$$
$$D^{\rm joint}_{c,i}=\ell(y_i,\tilde u_i)-\ell(y_i,\tilde u_i+\eta^*_c\delta_{c,i}),\qquad D^{G}_{c,i}=\ell(y_i,G_{te,i})-\ell(y_i,G_{te,i}+\eta^*_c\,\mathrm{clip}(h^{(k)}_c(x_i))).$$
Ứng viên hợp lệ nếu $\overline{D^{\rm joint}_c}>\gamma$. Điểm xếp hạng là
$$\mathrm{SNR}_c=\frac{\mathrm{mean}(D^{\beta}_c)}{\mathrm{sd}(D^{\beta}_c)},\qquad D^{\beta}_c=(1-\beta)D^{\rm joint}_c+\beta D^{G}_c .$$
Chọn $c_t=\arg\max\mathrm{SNR}_c$. Cập nhật $G^{(k)}_{tr},G^{(k)}_{te}$ bằng $\eta^*h^{(k)}$. Fit khối trên toàn S lên phần dư của $G_S$ để được $h_t$ và $H_t$. Ghi lại:
$$\mathrm{inc}^S_t=\eta^*\big(h_t(X_S)-W_{SS}h_t(X_S)\big),\qquad \mathrm{inc}^V_t=\eta^*\big(h_t(X_V)-W_{VS}h_t(X_S)\big).$$
Đường cong $C_t=\frac1{n_S}\sum_i\ell(y_i,\tilde u^{(t)}_i)$. Đường dừng ở $T=\arg\min_tC_t$.

*Lý do có β.* Gain hệ kép đơn thuần ưu tiên khối "bù cho chỗ yếu của bộ nhớ trên ngữ cảnh". Các khối đó có thể không phải quy luật ngoại suy được (Phát hiện 2). Thành phần $D^G$ ưu tiên khối có giá trị *tự thân*. Yêu cầu $\overline{D^{\rm joint}}>\gamma$ bảo đảm khối vẫn có ích cho hệ kép. β chỉ ảnh hưởng *đề xuất*, không ảnh hưởng tính hợp lệ.

## 15.5 Certification engine (tái dùng ECL)

- **Hệ tham chiếu (chỉ bộ nhớ):** $u^0_V=f_0+W_{VS}(y_S-f_0)$.
- **Checkpoint $c$:** $u^c_V=u^0_V+\mathrm{clip}\big(\sum_{t\le c}\mathrm{inc}^V_t,\pm M_c\big)$, với $M_c=q_{0.995}\big|\sum_{t\le c}\mathrm{inc}^S_t\big|$.
- **Thống kê:** $Z_i=\big(\ell(y_i,u^0_i)-\ell(y_i,u^c_i)-\gamma\big)/(\delta M_c+\gamma)\in[-1,1]$.
- **E-process và chứng nhận:** như V1 §15.5 (lưới $\Lambda$, ngưỡng $\log(1/a^\star)$).
- **Baseline mode (mặc định):** checkpoint hình học $\{1,2,4,\dots\}\cup\{T\}$, mức $\alpha/|\mathcal C|$. Chọn checkpoint được chứng nhận có V-loss nhỏ nhất. Không có chứng nhận thì đầu ra là hệ chỉ-bộ-nhớ.
- **Monotone mode:** fixed-sequence, như V1, dùng trên $(u^{a},u^{c})$.

## 15.6 Dự đoán và refit

**Dự đoán (mô hình đã chứng nhận, fit trên S).** Với các đoạn đã chứng nhận $(a,b,M)$:
$$u(x)=f_0+W_S(x)(y_S-f_0)+\sum_{(a,b,M)}\mathrm{clip}\Big(\sum_{t=a+1}^{b}\eta_t\big(h_t(x)-W_S(x)h_t(X_S)\big),\pm M\Big).$$

- **Lesion** (`memory=False`): $G(x)=f_0+\sum_t\eta_t\,\mathrm{clip}(h_t(x),\pm H_t)$.
- **Đường không cổng** (`path=True`): như trên nhưng dùng toàn bộ đường $1..T$, không clip đoạn.

**Refit (không chứng nhận; H23).** Phát lại cấu trúc đã chứng nhận (loại khối, thứ tự, $\eta$) trên $S\cup V$: $G_{\rm rf}$. Bộ nhớ mới được dựng trên ngữ cảnh $(X_{S\cup V},\ y-G_{\rm rf})$, gồm cả $\lambda$, $\gamma_k$, $q_{05}$ mới. Dự đoán là $G_{\rm rf}(x)+W_{\rm rf}(x)(y-G_{\rm rf})$.

## 15.7 Siêu tham số và lý do

- $\alpha=0.05$, $\gamma=0$, `val_frac`=0.4, $K=3$: như V1.
- $T_{\max}=32$. Smoke cho thấy tăng lên 64 không đổi kết quả (H24). Lý do là checkpoint được chứng nhận, không phải trần.
- $\beta=0.5$: được kiểm định thưa ở {0, 0.5, 1} trong J1.6.
- Thư viện chỉ họ additive {CONST, LIN, SHAPE, PAIR}. Bộ nhớ đã bắt cấu trúc cục bộ, nên TREE, GBLOCK, RFF của V1 bị loại để G giữ tính giải thích và ngoại suy.
- Bộ nhớ: $\gamma_k$ theo median heuristic; $\lambda$ theo LOO dạng đóng. Không tune theo V.
- Ngưỡng quen thuộc: quantile 5%. Độ nhạy {2%, 10%} chưa có giả thuyết hay job riêng (backlog, giữ thưa).

## 15.8 Đặc tả phân loại nhị phân (J2.6, chưa cài)

- **Loss:** log-loss bị cắt ($\bar p\in[10^{-3},1-10^{-3}]$, $L_\ell=1$).
- **Hệ kép trên logit:** $u=G+F(x;X_{\rm ctx},r)$ với $r$ là phần dư gradient $y-\bar p(G)$, nhân với hệ số $1/\max(\bar p(1-\bar p),0.05)$ (bước Newton cục bộ, chặn). Bộ nhớ là kernel ridge trên $r$ đã chặn ở $\pm4$.
- **Với TFM phân loại:** dùng logit của TFM với ngữ cảnh gốc, và *offset* $G$ được đưa vào như đặc trưng phụ. Đây là phương án dự phòng nếu không truyền được offset. Phải đánh dấu "không còn công thức Δ đóng" và dùng công thức tổng quát của 15.3.
- **Chứng nhận:** như hồi quy, với $B=M+\gamma$.

## 15.9 Các lựa chọn thiết kế bị loại (và lý do)

- *Gain trên phần dư cố định* (boosting lên bộ nhớ): bỏ qua việc bộ nhớ thích nghi lại, nên chứng nhận cả cấu trúc dư thừa. Được giữ làm ablation (J2.2).
- *Hệ chậm có TREE/GBLOCK:* làm mờ ranh giới với bộ nhớ, G mất khả năng ngoại suy (cây là hằng ngoài miền).
- *Bộ nhớ học được (attention huấn luyện trên S):* phải tách thêm dữ liệu để tránh rò rỉ, nên để backlog (I39).
- *Cổng mới lạ mềm theo phương sai posterior Gaussian:* cần thêm giả định nhiễu, nên để backlog (D21). Phiên bản mật độ đơn giản hơn và không có tham số.
- *Chứng nhận so với hằng số như V1:* bảo đảm yếu (Ins-4).

# 17. Algorithm Pseudocode

```
ALGORITHM EGC.fit(X, y; α=0.05, γ=0, val_frac=0.4, K=3, T_max=32, β=0.5, novelty=True, seed)
  # ---------- 0. chia dữ liệu (một lần, trước mọi thứ)
  (S, V) ← random_split(X, y, test_size=val_frac, seed)
  loss ← Huber(δ = 1.345·1.4826·MAD(y_S))           # δ←1.345·max(sd,1e-6) nếu MAD=0
  f0 ← median(y_S)
  # ---------- 1. hệ nhanh trên S (không đọc V)
  MEM_S ← KernelMemory(X_S, y_S, seed, novelty)      # γ_k, λ (LOO), q05 từ S
  W_SS ← MEM_S.weights(X_S);  W_VS ← MEM_S.weights(X_V)
  u0_V ← f0 + W_VS (y_S − f0)                        # hệ tham chiếu: chỉ bộ nhớ
  # ---------- 2. proposal engine (chỉ S)
  folds ← KFold(K, shuffle, seed).split(S)
  for k in 1..K:
      MEM_k ← KernelMemory(X_S[tr_k], y_S[tr_k], seed, novelty)
      W_k   ← MEM_k.weights(X_S[te_k]);  G_tr_k ← f0;  G_te_k ← f0
  G_S ← f0;  path ← [];  curve ← [OOF_joint_risk()]
  for t in 1..T_max:
      cands ← []
      for spec in library(X_S, current residual)      # CONST, LIN, SHAPE(j), PAIR(j,k) — PAIR từ 6 SHAPE tốt nhất
          for k: h_k ← fit(spec, X_S[tr_k], clip(y−G_tr_k, ±δ)); H_k ← q995|h_k(tr)|
                 o_te ← clip(h_k(X_S[te_k]),±H_k); o_tr ← clip(h_k(X_S[tr_k]),±H_k)
                 Δ[te_k] ← o_te − W_k o_tr ; u_joint[te_k] ← G_te_k + W_k (y[tr_k] − G_tr_k)
                 g0[te_k] ← G_te_k ; hte[te_k] ← o_te
          η ← golden_search_[0,1] Σ loss(y, u_joint + η Δ);  if η = 0: continue
          D_joint ← loss(y,u_joint) − loss(y,u_joint+ηΔ) ; D_G ← loss(y,g0) − loss(y,g0+η hte)
          if mean(D_joint) ≤ γ: continue
          D_β ← (1−β) D_joint + β D_G ;  cands.append(spec, η, SNR = mean(D_β)/sd(D_β), fold blocks)
      if cands = ∅: break
      best ← argmax SNR
      for k: G_tr_k += η·o_tr ; G_te_k += η·o_te         # cập nhật đường fold trung thực
      h ← fit(best.spec, X_S, clip(y_S − G_S, ±δ)); H ← q995|h(X_S)|
      hS ← clip(h(X_S),±H);  hV ← clip(h(X_V),±H);  G_S += η hS
      incS_t ← η (hS − W_SS hS);  incV_t ← η (hV − W_VS hS)
      path.append(spec, h, H, η, hS);  curve.append(OOF_joint_risk())
  T ← argmin curve;  path ← path[:T]
  # ---------- 3. certification engine (ECL, baseline mode)
  C ← {1,2,4,…} ∩ [1,T) ∪ {T}
  for c in C:
      M_c ← q995 | Σ_{t≤c} incS_t |   ;  if M_c = 0: skip
      u_c_V ← u0_V + clip(Σ_{t≤c} incV_t, ±M_c)
      Z ← (loss(y_V,u0_V) − loss(y_V,u_c_V) − γ) / (δ M_c + γ)     # assert Z ≥ −1
      cert_c ← MixtureBettingEProcess(Λ).run(Z, log(|C|/α))
  ĉ ← argmin_{c: cert_c} mean loss(y_V, u_c_V)   ;  segments ← [(0, ĉ, M_ĉ)] hoặc ∅
  return model(f0, MEM_S, path[:ĉ], segments, certificate)

ALGORITHM EGC.predict(x; memory=True, path=False)
  W ← MEM_S.weights(x)                                 # gồm s(x) nếu novelty
  if not memory: return f0 + Σ_t η_t clip(h_t(x),±H_t)  # lesion: chỉ G
  u ← f0 + W (y_S − f0)
  for (a,b,M) in segments (hoặc (0,T,∞) nếu path): u += clip(Σ_{t=a+1..b} η_t (clip(h_t(x),±H_t) − W hS_t), ±M)
  return u

ALGORITHM EGC.refit(X, y)                              # không chứng nhận (H23)
  G ← median(y);  for each certified step (spec, η): h ← fit(spec, X, clip(y−G,±δ)); G += η clip(h,±H)
  MEM_rf ← KernelMemory(X, y − G, seed, novelty);  predict_refit(x) = G(x) + MEM_rf.weights(x)(y − G)
```

**Điều kiện dừng.** Đường S dừng khi không còn ứng viên có gain hệ kép dương, hoặc khi $t=T_{\max}$. Đường được cắt tại argmin của đường cong OOF hệ kép. Chứng nhận dừng sau khi duyệt hết $\mathcal C$ (baseline) hoặc ở lần thất bại đầu tiên (monotone).

**Khởi tạo.** $G=f_0$ (median). Bộ nhớ trên ngữ cảnh S với nhãn $y_S$, dùng bởi tham chiếu $u^0$.

# 18. Software Architecture

```
egc-research/
├── docs/                         # PDF + .md/.json/.yaml của bộ tài liệu V2
├── ecl/                          # package (bản tham chiếu: code/ecl)
│   ├── evalue.py                 # [V1] MixtureBettingEProcess, mức α
│   ├── losses.py                 # [V1] Huber, ClippedSquared, ClippedLog
│   ├── candidates.py             # [V1] Spec, make_block, base_library, pair_library
│   ├── core.py                   # [V1] ECL (engine chứng nhận _certify_path dùng chung)
│   ├── egc.py                    # [V2] KernelMemory (+ novelty), EGC (fit/predict/refit, lesion, path)
│   ├── memory_tfm.py             # [TODO J2.0] TFMMemory: cùng giao diện weights()/predict_residual()
│   └── certificate.py            # [TODO] schema JSON chứng nhận
├── bench/                        # [TODO] loaders (OpenML/TabArena), splits, baselines, runner
├── experiments/
│   ├── smoke.py                  # [V1]
│   ├── egc_selective.py          # [V2] E1–E3 (đã chạy; Phụ lục B)
│   ├── egc_stepcap.py            # [V2] theo dõi một yếu tố (H24)
│   └── jobs/J*.py                # [TODO] một tệp mỗi job, đọc EXPERIMENT_REGISTRY.json
├── tests/  test_evalue.py [V1]  test_egc.py [V2]  test_invariants.py [TODO]
├── configs/egc_default.yaml      # sinh từ EXECUTION_PLAN.yaml: defaults_egc
└── results/<job_id>/             # status.json, *.csv, certificate_*.json, log
```

**Giao diện bộ nhớ (bắt buộc cho mọi F).** Một lớp bộ nhớ phải có:

- `__init__(X_ctx, y_ctx, seed, familiarity)`: không được đọc gì ngoài ngữ cảnh.
- `weights(Xq)`: trả ma trận $(n_q\times n_{\rm ctx})$ cho bộ nhớ tuyến tính, *hoặc*
- `predict_residual(Xq, r_ctx)`: cho bộ nhớ phi tuyến (TFM).

`EGC` dùng `weights` nếu có. Nếu không, nó dùng công thức Δ tổng quát (15.3). Mọi tham số tự chọn (λ, γ_k, q05) phải tính từ ngữ cảnh.

**Lớp EGC.**

- *Constructor:* `EGC(alpha, gamma, mode, schedule, rho, val_frac, n_folds, max_steps, families, n_top_pair_features, h_quantile, m_quantile, beta, familiarity, random_state)`.
- *Thuộc tính sau fit:* `memory_`, `steps_`, `path_`, `segments_`, `certificate_`, `oof_curves_`, `family_`, `f0_`, `loss_`, `n_S_`, `n_V_`, `fit_time_`.
- *Phương thức:* `predict(X, refit=False, memory=True, path=None)`, `refit(X, y)`, `recertify(mode)` (kế thừa).

**Tính tất định.** Mọi nguồn ngẫu nhiên đi qua `random_state`: chia, fold, mẫu con γ_k, khối. Với TFM GPU, ghi nhận sai khác số học, dung sai 1e-5.

# 19. Implementation Specification

## 19.1 Hiện trạng bản tham chiếu (`code/`)

- **Đã có [ĐÃ KIỂM CHỨNG chạy được]:**
  - `KernelMemory` (chuẩn hóa theo S, γ_k theo median, λ theo LOO dạng đóng, cổng mới lạ);
  - `EGC` hồi quy: đường fold trung thực trên hệ kép, xếp hạng β, line search η, đường cong OOF hệ kép, cắt argmin, chứng nhận baseline/monotone qua `_certify_path` của ECL so với hệ chỉ-bộ-nhớ;
  - `predict` (lesion, path), `refit`;
  - `experiments/egc_selective.py`, `experiments/egc_stepcap.py` và kết quả JSON;
  - `tests/test_egc.py` (V2).
- **Còn thiếu (Coding Agent thực hiện, theo thứ tự ưu tiên):**
  1. `tests/test_invariants.py` cho EGC (19.4).
  2. Biến thể ablation (J2.2): `gate=False`, `crossfit="naive"`, `beta=0`, `familiarity=False` (đã có), `residual_gain="fixed"` (boosting lên bộ nhớ).
  3. Hạ tầng benchmark và dữ liệu thật (J1.5).
  4. `TFMMemory` (J2.0).
  5. Phân loại (J2.6, đặc tả 15.8).
  6. Nyström cho n > 8000 (J2.8).
  7. `certificate.py`.

## 19.2 Quy tắc số học

- Như V1: log-space, assert $Z\ge-1-10^{-9}$, golden-section 25 vòng, Huber δ dự phòng.
- **Bộ nhớ.** Dùng `eigh` của $K$ đối xứng. LOO: $1-H_{ii}$ chặn dưới $10^{-6}$. $\gamma_k$: median của khoảng cách bình phương *dương* trên mẫu con ≤ 500 điểm; chặn dưới $10^{-12}$. NaN → 0 sau chuẩn hóa (trung bình S).
- **Cổng mới lạ.** $q_{05}$ chặn dưới bởi số dương nhỏ nhất của float. $s(x)$ clip vào $[0,1]$.
- **Δ.** Tính bằng tích ma trận–vector với $W$ đã lưu. Không tính lại $(K+\lambda I)^{-1}$ mỗi ứng viên.

## 19.3 Trường hợp đặc biệt

| Trường hợp | Xử lý |
|:--|:--|
| $n<300$ | Cảnh báo: power rất thấp. Đầu ra thường bằng hệ chỉ-bộ-nhớ. Với kernel memory ở n nhỏ, cân nhắc TFM (Phát hiện 4) |
| $n_S>8000$ (kernel dense) | Bắt buộc Nyström hoặc TFM; báo lỗi nếu không có |
| $d$ lớn (> 200) | Cổng mới lạ kém thông tin (mật độ RBF). Ghi cảnh báo; dùng embedding TFM nếu có |
| Không bước nào được chứng nhận | Trả hệ chỉ-bộ-nhớ. Đây là hành vi đúng (ví dụ σ=4 trong smoke) |
| $M_c=0$ | Bỏ qua checkpoint (Mệnh đề 10a) |
| $y$ hằng | Trả $f_0$ |

## 19.4 Bất biến phải có test tự động

1. Thay $y_V$ bằng nhiễu không đổi `path_`, `family_`, hay tham số bộ nhớ ($\lambda,\gamma_k,q_{05}$): proposal và bộ nhớ không đọc V.
2. Hoán vị thứ tự V giữ nguyên `path_`.
3. $Z\ge-1$ trên 500 lần chạy ngẫu nhiên.
4. Cùng seed cho cùng `certificate_`.
5. Khi không có bước nào được chứng nhận, `predict(X)` trùng hệ chỉ-bộ-nhớ đến 1e-10.
6. `predict(memory=False)` không phụ thuộc $y_S$ ngoài qua G (kiểm tra bằng cách đổi $y_S$ sau fit). Đây là test cấu trúc lesion.
7. Với `familiarity=True`, tại điểm cách xa ngữ cảnh (đặc trưng = 100), `predict` = $f_0+\sum_{\rm đoạn}\mathrm{clip}(\sum\eta_t\,\mathrm{clip}(h_t,\pm H_t),\pm M)$ đến 1e-6 (Mệnh đề 11b).
8. Dưới null, false consolidation ≤ α + 3SE trên 200 lần chạy (J1.2).
