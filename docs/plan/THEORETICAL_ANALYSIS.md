# THEORETICAL ANALYSIS — EGC v2.0

*Trích Mục 16 của Research Master Plan V2.0. Tham chiếu [Rxx] xem Mục 30 / RESEARCH_MASTER_PLAN.md.*


# 16. Theoretical Analysis

**Bối cảnh chung.**

- $U$ là mọi nguồn ngẫu nhiên nội bộ (phép chia, seed, mẫu con để chọn $\gamma_k$).
- Mọi đối tượng sau đều đo được theo $\sigma(S,U)$: tham số bộ nhớ ($\gamma_k,\lambda,q_{05}$), các hàm $W_S(\cdot)$, khối $h_t$, $\eta_t$, $H_t$, $M_c$, tập checkpoint, và với bộ nhớ TFM, cả trọng số tiền huấn luyện (độc lập dữ liệu).
- Theo (A3), $V$ i.i.d. $P$ và độc lập với $(S,U)$.
- Nhãn: **[ĐỊNH LÝ]** chứng minh đầy đủ; **[PHÁC THẢO]**; **[CONJECTURE]**.

## 16.1 Engine chứng nhận (kế thừa V1, chứng minh đầy đủ)

**Lemma 1 (e-process trộn) [ĐỊNH LÝ].** Cho dãy $(Z_i)$ thích nghi với lọc $(\mathcal G_i)$, $Z_i\ge-1$ và $\mathbb E[Z_i\mid\mathcal G_{i-1}]\le0$. Với $\lambda\in[0,1)$, đặt $W_m(\lambda)=\prod_{i\le m}(1+\lambda Z_i)$. Với trọng số $\pi_\lambda\ge0$, $\sum\pi_\lambda=1$ trên lưới hữu hạn $\Lambda$, đặt $\mathcal M_m=\sum_\lambda\pi_\lambda W_m(\lambda)$. Khi đó $\Pr(\exists m:\mathcal M_m\ge1/a)\le a$ với mọi $a\in(0,1]$.

*Chứng minh.* $1+\lambda Z_i\ge1-\lambda>0$ nên $W_m\ge0$. Ta có $\mathbb E[W_m\mid\mathcal G_{m-1}]=W_{m-1}(1+\lambda\,\mathbb E[Z_m\mid\mathcal G_{m-1}])\le W_{m-1}$, nên $W(\lambda)$ là supermartingale không âm với $W_0=1$. Tổ hợp lồi của các supermartingale không âm là supermartingale không âm, với $\mathcal M_0=1$. Bất đẳng thức cực đại của Ville [R25] cho $\Pr(\sup_m\mathcal M_m\ge c)\le\mathcal M_0/c$. $\square$

**Định lý 1 (một chứng nhận) [ĐỊNH LÝ].** Cho $g_a,g_c$ đo được theo $\sigma(S,U)$ sao cho $|\ell(y,g_c(x))-\ell(y,g_a(x))|\le L_\ell M$ với mọi $(x,y)$; điều này được bảo đảm bởi clip $\pm M$ và tính Lipschitz. Nếu $H_0:R(g_a)-R(g_c)\le\gamma$ đúng, thì $\Pr(\text{chứng nhận ở mức }a^\star\mid S,U)\le a^\star$.

*Chứng minh.* $D_i\ge-L_\ell M$ kéo theo $Z_i=(D_i-\gamma)/(L_\ell M+\gamma)\ge-1$. Có điều kiện theo $(S,U)$, các $Z_i$ i.i.d. với kỳ vọng $(R(g_a)-R(g_c)-\gamma)/B\le0$. Áp dụng Lemma 1 với $\mathcal G_i=\sigma(S,U,v_1,\dots,v_i)$. $\square$

**Định lý 2 (path, monotone, fixed-sequence) [ĐỊNH LÝ].** Lịch checkpoint chỉ phụ thuộc $S$ và checkpoint đã chứng nhận trước đó. Do vậy, trên nhánh "mọi kiểm định trước đều chứng nhận", nó sinh ra một dãy đoạn $(a_k,c_k)$ và mô hình $g_k$ đo được theo $\sigma(S,U)$. Thủ tục kiểm định $k=1,2,\dots$ theo thứ tự, mỗi kiểm định ở mức $\alpha$ *đầy đủ* trên *toàn bộ* V, và dừng tại lần thất bại đầu tiên. Khi đó
$$\Pr\big(\exists k\text{ được chứng nhận mà }H_{0,k}:R(g_{k-1})-R(g_k)\le\gamma\text{ đúng}\ \big|\ S,U\big)\le\alpha,$$
và trên biến cố bù: $R(g_k)<R(g_{k-1})-\gamma$ với mọi đoạn được chứng nhận.

*Chứng minh.* Đặt $k^*=\min\{k:H_{0,k}\text{ đúng}\}$, đo được theo $\sigma(S,U)$. Nếu không tồn tại thì khẳng định hiển nhiên. Vì thủ tục dừng ở lần thất bại đầu tiên, một chứng nhận sai tại $k\ge k^*$ đòi hỏi kiểm định $k^*$ đã được thực hiện và được chứng nhận. Do đó biến cố cần chặn nằm trong {kiểm định $k^*$ chứng nhận}. Theo Định lý 1, xác suất của biến cố này $\le\alpha$. Lập luận không cần độc lập giữa các kiểm định dùng chung V. $\square$

**Định lý 3 (path, baseline mode) [ĐỊNH LÝ].** Với tập checkpoint $\mathcal C$ đo được theo $\sigma(S,U)$, nếu mỗi $g_c$ được kiểm định so với $f_0$ ở mức $\alpha/|\mathcal C|$, thì $\Pr(\exists c\in\mathcal C\text{ chứng nhận sai}\mid S,U)\le\alpha$. Vì vậy, *với mọi quy tắc chọn* $\hat c$ trong các checkpoint được chứng nhận (kể cả quy tắc dựa vào V-loss), với xác suất $\ge1-\alpha$: $R(g_{\hat c})<R(f_0)-\gamma$.

*Chứng minh.* Union bound trên $|\mathcal C|$ biến cố, mỗi biến cố có xác suất $\le\alpha/|\mathcal C|$ theo Định lý 1. Trên biến cố bù, *mọi* checkpoint được chứng nhận đều thỏa đối thuyết, nên quy tắc chọn không ảnh hưởng. $\square$

**Định lý 4 (fresh) [ĐỊNH LÝ].** Kiểm định thứ $\tau\le T_{\rm tests}$ ở mức $\alpha/T_{\rm tests}$ dùng các điểm $v_{p_\tau+1},v_{p_\tau+2},\dots$, trong đó $p_\tau$ là con trỏ sau khi kiểm định trước kết thúc. Ứng viên và ngân sách có thể phụ thuộc $S,U$ và mọi điểm V đã dùng. Khi đó FWER $\le\alpha$.

*Chứng minh.* Đặt $\mathcal G_\tau=\sigma(S,U,v_1,\dots,v_{p_\tau})$; $p_\tau$ là thời điểm dừng đối với lọc tự nhiên của dãy V được bổ sung $(S,U)$. Vì dãy V i.i.d., các điểm sau $p_\tau$ là i.i.d. $P$ và độc lập với $\mathcal G_\tau$ (tính Markov mạnh của dãy i.i.d.). Ứng viên thứ $\tau$ đo được theo $\mathcal G_\tau$, nên áp dụng Định lý 1 có điều kiện, rồi union bound trên $\le T_{\rm tests}$ kiểm định. $\square$

**Định lý 5 (reuse) [ĐỊNH LÝ].** Tại vòng $a$ và thứ hạng $j\le L$, ứng viên là hàm của $(S,U)$ và lịch sử thứ hạng được chấp nhận $h\in[L]^{a-1}$. Kiểm định ở mức $\alpha/(A_{\max}L^a)$ trên toàn bộ V cho FWER $\le\alpha$.

*Chứng minh.* Liệt kê mọi cặp $(h,j)$. Ứng viên của mỗi cặp là cố định khi biết $(S,U)$, nên Định lý 1 áp dụng cho từng cặp. Tổng các mức: $\sum_{a\le A_{\max}}L^{a-1}\cdot L\cdot\alpha/(A_{\max}L^a)=\alpha$. $\square$

**Hệ quả 1 (cải thiện an toàn) [ĐỊNH LÝ].** Nếu $f_0$ là bất kỳ predictor nào đo được theo $\sigma(S,U)$ (ví dụ GBDT fit trên S), thì với xác suất $\ge1-\alpha$ đầu ra $f_{\rm out}$ của ECL thỏa $R(f_{\rm out})\le R(f_0)$. Cụ thể: $R(f_{\rm out})<R(f_0)-A\gamma$ (monotone, $A$ đoạn) hoặc $R(f_{\rm out})<R(f_0)-\gamma$ khi có chứng nhận (baseline). *Phạm vi:* bảo đảm áp dụng cho mô hình fit trên S, **không** cho bản refit trên $S\cup V$.


## 16.2 Tính hợp lệ của cổng hợp nhất

**Định lý 6 (cổng trên hệ kép) [ĐỊNH LÝ].** Xét EGC ở baseline mode. Hệ tham chiếu là $u^0(x)=f_0+W_S(x)(y_S-f_0)$, checkpoint $c\in\mathcal C$ là
$$u^c(x)=u^0(x)+\mathrm{clip}\Big(\sum_{t\le c}\eta_t\big(h_t(x)-W_S(x)h_t(X_S)\big),\pm M_c\Big),$$
và loss Huber $\ell_\delta$ với $\delta$ tính từ S. Khi đó
$$\Pr\Big(\exists c\in\mathcal C\ \text{được chứng nhận mà}\ R(u^0)-R(u^c)\le\gamma\ \Big|\ S,U\Big)\le\alpha .$$
Do đó, với mọi quy tắc chọn trong các checkpoint được chứng nhận, với xác suất $\ge1-\alpha$: $R(u_{\rm out})<R(u^0)-\gamma$ khi có chứng nhận, và $u_{\rm out}=u^0$ khi không có.

*Chứng minh.* Ta kiểm tra điều kiện của Định lý 3 với $g_a=u^0$ và $g_c=u^c$.

1. *Đo được:* $W_S(x)=s(x)k(x,X_S)(K+\lambda I)^{-1}$, trong đó $k$ dùng $\gamma_k$ và chuẩn hóa từ S, $\lambda$ chọn bằng LOO trên S, $s$ dùng $q_{05}$ từ S. Vậy với mỗi $x$ cố định, $W_S(x)$ là hàm đo được của $(S,U)$. Tương tự cho $h_t$, $\eta_t$ (line search trên OOF của S), $M_c$ (quantile trên S) và $\mathcal C$. Vậy $u^0$, $u^c$ là predictor cố định khi biết $(S,U)$.
2. *Bị chặn:* $|u^c(x)-u^0(x)|\le M_c$ do clip; $\ell_\delta$ là $\delta$-Lipschitz theo $u$. Vậy $|\ell(y,u^0(x))-\ell(y,u^c(x))|\le\delta M_c$ với mọi $(x,y)$, và $Z_i\in[-1,1]$.

Áp dụng Định lý 1 cho từng $c$ ở mức $\alpha/|\mathcal C|$, rồi union bound (Định lý 3). $\square$

*Nhận xét.* Tính hợp lệ không phụ thuộc vào cách đề xuất khối (gradient, β, LLM, con người), miễn đề xuất chỉ dùng S. Đó là Ins-5.

**Hệ quả 2 (không tệ hơn bộ nhớ) [ĐỊNH LÝ].** Với xác suất $\ge1-\alpha$: $R(u_{\rm out})\le R(u^0)$. Khi bộ nhớ là TFM, $u^0$ chính là TFM dùng ngữ cảnh S. Phạm vi: mô hình fit trên S. Bản refit không có bảo đảm (H23).

*Giới hạn trung thực.* Bảo đảm chỉ có giá trị bằng mốc $u^0$. Với bộ nhớ kernel ở n nhỏ, $u^0$ yếu, nên "không tệ hơn $u^0$" không loại trừ việc tệ hơn HGB. Smoke n=500 cho thấy đúng điều đó (Phát hiện 4).

**Mệnh đề 10 (cấu trúc dư thừa không được chứng nhận) [ĐỊNH LÝ].**

- (a) *Dư thừa chính xác.* Nếu với mọi $t\le c$, $h_t(x)=W_S(x)h_t(X_S)$ với $P_X$-hầu hết $x$, thì $u^c=u^0$ $P_X$-h.k.n. Khi đó $H_0$ đúng với mọi $\gamma\ge0$, và với $\gamma>0$ checkpoint $c$ không bao giờ được chứng nhận ($Z_i=-1$ với mọi $i$). Quy ước cài đặt: checkpoint có $M_c=0$ bị bỏ qua.
- (b) *Dư thừa xấp xỉ.* Nếu $\sup_x|h_t(x)-W_S(x)h_t(X_S)|\le\varepsilon_t$, thì $|R(u^c)-R(u^0)|\le\delta\sum_{t\le c}\eta_t\varepsilon_t$. Vì vậy, với $\gamma\ge\delta\sum\eta_t\varepsilon_t$, xác suất chứng nhận $c$ là $\le\alpha/|\mathcal C|$.

*Chứng minh.* (a) Thay vào định nghĩa của $u^c$: tổng trong clip bằng 0. Với $\gamma>0$, $Z_i=-\gamma/\gamma=-1$, nên $W_m(\lambda)=(1-\lambda)^m\le1$ và không bao giờ vượt $1/a^\star>1$. (b) Lipschitz của $\ell_\delta$ và $|\mathrm{clip}(a)|\le|a|$ cho $|u^c-u^0|\le\sum\eta_t\varepsilon_t$. Khi đó $H_0$ đúng, và áp dụng Định lý 6. $\square$

*Ý nghĩa và tương phản.* Một quy trình "boosting lên bộ nhớ" kiểm định gain của $h$ trên phần dư *cố định* $y-u^0$. Quy trình đó có thể chứng nhận $h$ ngay cả khi bộ nhớ, sau khi đặt lại trên phần dư mới, sẽ tự tái tạo $h$. Khi ấy hai thành phần đếm cùng một tín hiệu hai lần. Mệnh đề 10 không đúng cho quy trình đó. J1.2 (SYN-REDUND) và biến thể J2.2 đo khác biệt này.

*Lưu ý kỹ thuật.* Với kernel ridge, $W_S(x)\mathbf 1\ne1$ nói chung (hàng không chuẩn hóa), nên khối CONST *không* dư thừa chính xác. Điều này đúng với thực tế: bộ nhớ ridge co về 0, và dịch hằng có giá trị thật.

**Mệnh đề 11 (cổng mới lạ) [ĐỊNH LÝ].**

- (a) Vì $s(\cdot)$ chỉ phụ thuộc $(S,U)$, Định lý 6 và Hệ quả 2 giữ nguyên khi có cổng mới lạ.
- (b) Với kernel RBF, nếu $\|z(x)\|\to\infty$ thì $\bar k(x)\to0$, nên $s(x)\to0$, $W_S(x)\to0$, và
$$u(x)\ \to\ f_0+\sum_{(a,b,M)}\mathrm{clip}\Big(\sum_{t=a+1}^b\eta_th_t(x),\pm M\Big).$$
Đây là phần tri thức đã chứng nhận (với clip theo đoạn).

*Chứng minh.* (a) như Định lý 6, bước 1. (b) $0\le k\le1$ và $k(x,x_j)\to0$ với mọi $j$ cố định; số $j$ hữu hạn. $\square$

*Giới hạn.* Mệnh đề 11(b) nói *cái gì* được dùng ngoài miền, không nói nó *đúng*. Khối SHAPE dạng cây là hằng ngoài miền; chỉ LIN (và PROJ, ký hiệu) thật sự ngoại suy. Đây là lý do ngoại suy của EGC trong smoke vẫn kém ECL-v1. ECL-v1 dùng nhiều LIN hơn vì không có bộ nhớ cạnh tranh tín hiệu (Phát hiện 1, H24).

## 16.3 Độ phức tạp bị chặn bởi bằng chứng; power

Các kết quả dưới đây của V1 giữ nguyên cho EGC, với $Z$ là thống kê của hệ kép.


**Mệnh đề 4 [ĐỊNH LÝ].** Vì $|D|\le L_\ell M$, ta có $Z\in[-1,1]$, nên $\mathcal M_m\le(1+\lambda_{\max})^m$.

- (a) *Fresh:* mỗi chứng nhận cần ít nhất $\log(T_{\rm tests}/\alpha)/\log(1+\lambda_{\max})$ điểm tươi. Do đó số bước được chấp nhận $A\le n_V\log(1+\lambda_{\max})/\log(T_{\rm tests}/\alpha)$. Với mặc định: $A\le0.10\,n_V$.
- (b) *Reuse:* chứng nhận ở vòng $a$ đòi hỏi $n_V\log(1+\lambda_{\max})\ge\log(A_{\max}L^a/\alpha)$. Suy ra $A\le\big(n_V\log(1+\lambda_{\max})-\log(A_{\max}/\alpha)\big)/\log L$.
- (c) *Monotone với $\gamma>0$:* trên biến cố tốt của Định lý 2, $A\le(R(f_0)-\inf_fR(f))/\gamma$.

*Diễn giải.* Độ phức tạp (số quyết định cấu trúc được chấp nhận) bị chặn bởi *bằng chứng*, đo bằng nats của $V$ hoặc bằng mức cải thiện tối thiểu, chứ không bởi một hyperparameter capacity. Các cận này lỏng. Độ chặt chưa có job đo riêng trong V2.



**Mệnh đề 5 (số mẫu cần để chứng nhận) [PHÁC THẢO].** Xét một ứng viên cố định với $Z$ i.i.d. trong $[-1,1]$, $\mu=\mathbb EZ>0$, $s^2=\mathbb EZ^2$. Đặt $\lambda^*=\mu/(2s^2)$, $g^*=\mu^2/(4s^2)$ và giả sử $\lambda^*\in[0.005,0.5]$. Khi đó lưới $\Lambda$ (tỉ số liên tiếp $r=(0.9/0.005)^{1/19}\approx1.314$) chứa $\lambda_k\in[\lambda^*/r,\lambda^*]$. Dùng $\log(1+x)\ge x-x^2$ với $|x|\le\frac12$:
$$\mathbb E\log(1+\lambda_kZ)\ \ge\ \lambda_k\mu-\lambda_k^2s^2\ \ge\ (2/r-1/r^2)\,g^*\ \ge\ 0.94\,g^*.$$
Vì $\log\mathcal M_m\ge\log W_m(\lambda_k)-\log20$, luật số lớn cho thấy việc chứng nhận xảy ra hầu chắc chắn. Thời điểm vượt ngưỡng xấp xỉ
$$m\approx\frac{\log(1/a^\star)+\log20}{0.94\,g^*}\approx4.26\,\frac{s^2}{\mu^2}\big(\log\tfrac1{a^\star}+3.0\big).$$
Phiên bản xác suất cao hữu hạn mẫu suy ra từ bất đẳng thức tập trung cho martingale có số gia bị chặn ($\log(1+\lambda_kZ)\in[\log\frac12,\log\frac32]$). Việc viết chặt bước này là nhiệm vụ lý thuyết T-1 (Mục 31).

*Hệ quả định lượng.*

- (i) Với $a^\star=0.05$: $m\approx25.6\,s^2/\mu^2$. Một z-test một phía cỡ mẫu cố định, power 80%, cần $\approx6.2\,\sigma^2/\mu^2$. "Giá của anytime-validity và trộn" vì thế khoảng **4×**.
- (ii) Khi $s^2/\mu^2=\mathbb E[D^2]/\mu_D^2$, đại lượng này *không phụ thuộc* $B$ miễn là $\lambda^*\le0.5$, tức là $B\le\mathbb E[D^2]/\mu_D$. Khi $B$ lớn hơn, $\lambda$ bị chặn ở $\lambda_{\max}$ và tốc độ tăng chỉ còn $\approx\lambda_{\max}\mu_D/B$ mỗi mẫu. Đây là cơ sở định lượng cho việc chọn Huber và clip $M$ (V1).


*Áp dụng cho EGC.* Với $\mu$ và $s^2$ tính cho $Z$ của *hệ kép*, power phụ thuộc vào phần $\Delta$, không phải $h$. Bộ nhớ càng mạnh thì $|\Delta|$ càng nhỏ và càng khó chứng nhận. Đây là hành vi mong muốn: khi bộ nhớ đã tốt, thêm cấu trúc ít giá trị dự đoán.

## 16.4 Tốc độ và lợi ích của hợp nhất

**Mệnh đề 9 (giảm tốc độ nhờ hợp nhất) [PHÁC THẢO].**

*Giả thiết.* $\mathcal X=[0,1]^d$, mật độ $p_X$ bị chặn trên và dưới, nhiễu dưới-Gauss. Đặt $f=g+r$, trong đó:

- $g(x)=\sum_{j\in A}g_j(x_j)$ với $|A|=a$ và $g_j$ thuộc lớp Hölder $\mathcal H^s([0,1])$;
- $r\in\mathcal H^s([0,1]^d)$ với $\|r\|_\infty\le\rho$.

*Ba sự kiện cổ điển (thừa nhận, không chứng minh lại):*

- (i) Ước lượng cộng tính tối ưu đạt $\mathbb E\|\hat g-g\|^2\lesssim a\,n^{-2s/(2s+1)}$ khi $r\equiv0$ [R101].
- (ii) Smoother phi tham số trên $d$ chiều đạt $\mathbb E\|\hat f-f\|^2\asymp n^{-2s/(2s+d)}$ (minimax trên $\mathcal H^s([0,1]^d)$).
- (iii) Nếu $\hat g$ có sai số $e_g$ và bộ nhớ ước lượng phần dư $f-\hat g$, thì sai số hệ kép $\lesssim e_g+\min\{\|f-\hat g\|^2_\infty,\ C(\|r\|,\|g-\hat g\|)\,n^{-2s/(2s+d)}\}$.

*Khẳng định.* Nếu G của EGC đạt được (i) trên $g$, thì sai số của hệ kép là
$$\lesssim a\,n^{-2s/(2s+1)}+\min\big\{\rho^2,\ n^{-2s/(2s+d)}\big\}.$$
Khi $\rho\to0$ (cấu trúc thấp chiều chiếm ưu thế), số hạng đầu chi phối và tốc độ là của bài toán một chiều. Sai số của bộ nhớ thuần vẫn $\asymp n^{-2s/(2s+d)}$.

*Bước còn thiếu để thành định lý:*

- (1) Chứng minh đường greedy cộng tính (SHAPE, cây 16 lá) đạt tốc độ (i). Cây 16 lá cố định *không* đạt được, nên cần số lá tăng theo n.
- (2) Phân tích tương tác giữa G và bộ nhớ, tương tự backfitting.
- (3) Ảnh hưởng của chứng nhận: chỉ thêm $O(\log(1/\alpha)/n_V)$ theo Mệnh đề 5, cần viết chặt.

*Kiểm chứng số:* J2.3 và J3.5 (H21).

**Mệnh đề 12 (lợi ích triệt tiêu ở hai đầu) [PHÁC THẢO; phần (b) là ĐỊNH LÝ].** Đặt $\mathrm{Gain}(n)=\mathbb E[R(u^0_n)-R(u_{{\rm out},n})]$.

- (a) Nếu với mọi ứng viên có thể có $n_V\,g^*\ll\log(|\mathcal C|/\alpha)$, thì xác suất chứng nhận $\to$ không đáng kể (Mệnh đề 5). Khi đó $\mathrm{Gain}(n)\le(R(u^0_n)-R^*)\Pr(\text{chứng nhận})+\alpha\cdot(\text{tổn thất tối đa})$, rất nhỏ.
- (b) Nếu bộ nhớ nhất quán, $R(u^0_n)\to R^*$, thì $\mathrm{Gain}(n)\le R(u^0_n)-R^*\to0$ (vì $R(u_{\rm out})\ge R^*$).

Vậy nếu Gain dương ở đâu đó thì nó có cực đại nội tại. Đây là dạng học máy của dự đoán Go-CLS "lợi ích hợp nhất lớn nhất ở lượng dữ liệu vừa phải". *Kiểm chứng:* H06, J2.3.

## 16.5 Liên hệ Go-CLS và các diễn giải

- **Tương ứng.** Bảng dưới ánh xạ các khái niệm Go-CLS [R69] sang EGC.

  | Go-CLS | EGC |
  |:--|:--|
  | Hồi hải mã (ghi nhớ từng ví dụ) | F (ngữ cảnh + bộ nhớ) |
  | Vỏ não học trò (chậm, tổng quát) | G |
  | Thầy (môi trường) có nhiễu với SNR | $P$ với $f$ và nhiễu |
  | Mức hợp nhất tối ưu theo SNR | Độ dài đoạn được chứng nhận |
  | Overfit khi hợp nhất toàn phần | Đường không cổng tệ hơn ở SNR thấp (H22) |
  | Amnesia phân bậc | Đường cong lesion (H11) |

- **Khác biệt.** Go-CLS giả định hệ thống "biết" mức tối ưu, và dùng early stopping theo lỗi tổng quát hóa thật. EGC *đo* bằng V với bảo đảm, nên bảo thủ hơn. Cái giá là power (Mệnh đề 5).
- **Conjecture 4 (xấp xỉ quy tắc tối ưu Go-CLS).** Trong mô hình thầy–trò tuyến tính với đầu vào Gauss, $N$ chiều, $P$ mẫu, và thư viện gồm các khối LIN trên tập con tọa độ ngẫu nhiên, thì
$$R(\text{EGC})-R(\text{Go-CLS tối ưu})=O\big(\sqrt{\log(1/\alpha)/n_V}\big).$$
Kiểm chứng: J3.6.
- **Diễn giải V-information [R99] (Nhận xét).** $\mathbb E[D^{\rm joint}]$ bằng mức giảm entropy dự đoán (với log-loss) khi thêm lớp hàm của $h$ vào hệ có $F$. Đó là "thông tin dùng được có điều kiện". Cổng chỉ hợp nhất khi thông tin dùng được có điều kiện dương với bằng chứng.
- **Diễn giải MDL.** Như V1. $\log$ e-value là số nats nén thêm trên V. $\gamma>0$ là "chi phí cố định" của một quy luật, gợi lại trực giác Baldwin (Ins-6).

## 16.6 Kết quả kế thừa khác từ V1 (tính vững, cross-fitting, phỏng đoán)



**Mệnh đề 6 (khối trên đặc trưng nhiễu thuần) [ĐỊNH LÝ].** Cho $\ell(y,\cdot)$ lồi. Giả sử $X_A\perp\!\!\!\perp(X_{-A},Y)$, $f$ chỉ phụ thuộc $X_{-A}$, và $h=h(X_A)$ khả tích. Khi đó với mọi $\eta$:
$$R(f+\eta h)\ \ge\ R(f+\eta\,\mathbb E[h]).$$

*Chứng minh.* Bất đẳng thức Jensen có điều kiện cho $\mathbb E[\ell(Y,f+\eta h(X_A))\mid X_{-A},Y]\ge\ell(Y,f+\eta\,\mathbb E[h(X_A)\mid X_{-A},Y])$. Vế phải bằng $\ell(Y,f+\eta\mathbb Eh)$ do tính độc lập. Lấy kỳ vọng hai vế. $\square$

*Hệ quả.* Nếu $f$ "bão hòa dịch hằng" ($\sup_c[R(f)-R(f+c)]\le\gamma$, điều mà khối CONST bảo đảm xấp xỉ), thì $H_0$ đúng cho mọi khối nhiễu. Một đoạn chỉ gồm khối nhiễu vì thế được chứng nhận với xác suất $\le$ mức kiểm định. *Giới hạn trung thực:* chứng nhận diễn ra ở mức *đoạn*. Một khối nhiễu nằm cùng đoạn với khối hữu ích có thể "đi nhờ"; quan sát sơ bộ cho thấy điều này xảy ra ở baseline mode trên Friedman. Lõi chứng nhận chỉ có giá trị giải thích ở mức đoạn, và trong V2, H19 (J2.7) kiểm tra điều này trên thực nghiệm.

**Mệnh đề 7 (witness của kiểm định sai đặc tả = gradient hàm) [ĐỊNH LÝ].** Cho $\mathcal H$ là RKHS với kernel đo được, bị chặn ($\sup_xk(x,x)=\kappa^2$), $\mathbb EY^2<\infty$ và $R(f)=\frac12\mathbb E(Y-f(X))^2$ trên $\mathcal H$. Khi đó $R$ khả vi Fréchet và
$$\nabla R(f)=-w_f,\quad w_f=\mathbb E[(Y-f(X))\,k(X,\cdot)],\qquad \|w_f\|_{\mathcal H}^2=\mathbb E[\varepsilon\varepsilon' k(X,X')]=\mathrm{MMR}(f),$$
trong đó $\varepsilon=Y-f(X)$ và $(X',\varepsilon')$ là bản sao độc lập. MMR là thống kê kiểm định moment điều kiện của [R45].

*Chứng minh.* $R(f+g)-R(f)=-\mathbb E[\varepsilon\,g(X)]+\frac12\mathbb Eg(X)^2$. Theo tính tái tạo $g(X)=\langle g,k(X,\cdot)\rangle$, nên $\mathbb E[\varepsilon g(X)]=\langle g,w_f\rangle$ (tích phân Bochner tồn tại vì $\|\varepsilon k(X,\cdot)\|\le|\varepsilon|\kappa$). Phần dư thỏa $\frac12\mathbb Eg^2\le\frac12\kappa^2\|g\|^2=o(\|g\|)$. Cuối cùng $\|w_f\|^2=\langle\mathbb E[\varepsilon k(X,\cdot)],\mathbb E[\varepsilon'k(X',\cdot)]\rangle=\mathbb E[\varepsilon\varepsilon'k(X,X')]$. $\square$

*Hệ quả cho học biểu diễn (hướng RWK, I11).* Bước gradient đi theo witness của bác bỏ. *Chọn kernel tối đa power* nghĩa là tối đa $\widehat{\mathrm{MMR}}/\widehat{\mathrm{sd}}$, tức là ưu tiên RKHS có gradient *chuẩn hóa* lớn nhất. *Chọn kernel tối đa gradient* thì ưu tiên $\widehat{\mathrm{MMR}}$ lớn nhất. Hai tiêu chí khác nhau khi phương sai khác nhau. Xếp hạng SNR trong ECL/EGC là phiên bản rời rạc của tiêu chí thứ nhất.

**Mệnh đề 8 (cross-fitting trung thực) [ĐỊNH LÝ cho $\eta$ cố định].** Với đường fold trung thực và $\eta$ cố định, với mọi $i\in I^{te}_k$:
$$\mathbb E[D_{c,i}\mid S_{I^{tr}_k}]=R(f^{(-k)})-R\big(f^{(-k)}+\eta\,\mathrm{clip}(h^{(k)}_c)\big),$$
vì $f^{(-k)}$ và $h^{(k)}_c$ đo được theo $S_{I^{tr}_k}$ còn $(x_i,y_i)$ độc lập với chúng. Với OOF "ngây thơ", tức là các bước trước fit trên toàn S, $\tilde u_i$ phụ thuộc $y_i$ nên đẳng thức không còn đúng. *Giới hạn:* (i) $\eta^*$ gộp làm phát sinh độ lạc quan $O(1/n_S)$; (ii) $\max_c$ vẫn lạc quan (winner's curse). Chính vì vậy V là bắt buộc.

**Nhận xét (diễn giải MDL, I24).** Với log-loss và cược trên tỉ số likelihood ($\lambda=1$), $\log W_m$ bằng hiệu độ dài mã prequential trên V giữa hai mô hình. Ngưỡng $\log(1/\alpha)$ nats là "giá mô tả" của một quyết định. Diễn giải này chỉ chính xác trong trường hợp đó.

**Các phỏng đoán của V1 (vẫn áp dụng cho G với F ≡ 0):**

- **Conjecture 1 (nhất quán).** Thư viện chứa họ trù mật trong $L^2(P_X)$ (GBLOCK, RFF), $\rho_V$ cố định, $\alpha_n\to0$ với $\log(1/\alpha_n)=o(n)$, $\gamma=0$, baseline mode. Khi đó $R(f_{\rm out})\to R^*$ theo xác suất. *Trở ngại:* tính nhất quán của đường greedy theo SNR, vì các kết quả của [R35] đòi hỏi điều kiện bước và dừng khác.
- **Conjecture 2 (giá của chứng nhận).** Ở chế độ monotone, khoảng cách risk giữa mô hình chứng nhận và đường S không chứng nhận giảm theo $\tilde O(n_V^{-1/2})$ (trong V2 không có job riêng; backlog).
- **Conjecture 3 (thích nghi cấu trúc thưa).** Với hàm cộng tính thưa và ít tương tác, họ additive đạt tốc độ oracle của mô hình cộng tính thưa, sai khác thừa số log.


*Áp dụng cho EGC.* Mệnh đề 8 (cross-fitting trung thực) áp dụng cho $D^{\rm joint}$ với bộ nhớ fold $W^{(k)}$ chỉ dựng trên $I^{tr}_k$. Đó là lý do mỗi fold có bộ nhớ riêng (15.4).

## 16.7 Ổn định và định danh

- **Định danh.** Phân rã $u=G+F$ *không* định danh duy nhất. Cùng một $u$ có thể đạt bởi nhiều cặp. EGC chọn phân rã theo thứ tự đề xuất và bằng chứng. Tuyên bố giải thích chỉ là "các khối này *được chứng nhận cải thiện* hệ kép", không phải "đây là cấu trúc thật". H19 kiểm tra mức trùng khớp trên dữ liệu tổng hợp.
- **Ổn định theo seed.** Chưa có kết quả lý thuyết. Smoke cho thấy số bước chứng nhận dao động 16–32 giữa seed. J2.7 đo ổn định của tập khối.

## 16.8 Độ phức tạp tính toán

| Thành phần | Thời gian | Bộ nhớ |
|:--|:--|:--|
| Bộ nhớ kernel (mỗi ngữ cảnh $m$ điểm) | $O(m^2d+m^3)$ (eigendecomposition, LOO cho mọi λ miễn phí) | $O(m^2)$ |
| Số ngữ cảnh | $K$ fold + S + refit $=K+2$ | — |
| Đề xuất mỗi bước | $\lvert\mathcal H\rvert\cdot K\cdot\big(C_{\rm fit}(n_{tr})+n_{te}n_{tr}\big)$ (nhân $W^{(k)}h$) | $O(n_{te}n_{tr})$ mỗi fold |
| Chứng nhận | $O(\log T\cdot n_V\lvert\Lambda\rvert)$ | $O(Tn_V)$ |
| Dự đoán $n_q$ điểm | $O(n_qn_Sd+Tn_qn_S)$ | — |
| Bộ nhớ TFM | Chi phí bằng $(K+2)\times$ lời gọi TFM mỗi lần đặt ngữ cảnh. Công thức Δ tổng quát cần thêm 1 lời gọi mỗi ứng viên; xấp xỉ tuyến tính hóa qua một lần "probe" là phương án J2.0 | GPU |

**Đo thực tế [ĐÃ KIỂM CHỨNG trên prototype].** EGC mất 3.1 s (n=500), 5.4 s (n=1000) và 10.4 s (n=2000), với d=15, trên 2 lõi CPU. Giới hạn thực tế của bộ nhớ kernel dense là khoảng $n_S\approx8000$ (ma trận 512 MB). Nyström hoặc TFM là bắt buộc cho n lớn hơn (J2.8).
