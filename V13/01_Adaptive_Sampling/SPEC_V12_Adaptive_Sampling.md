# Research Execution Specification · V12 Adaptive Sampling

**Mục tiêu** — Xác định thay đổi phân phối của chỉ số được hỏi tiếp theo có đem lại lợi ích khi giữ nguyên V11 hay không. Không điều chỉnh lại bộ định tuyến, mô hình gốc, lịch xem bằng chứng, ngưỡng dừng sớm hay cách chọn tỷ lệ cập nhật để cải thiện thứ hạng. Không đưa kết quả thăm dò vào bảng chính.

## 1. Phạm vi và dữ liệu

Xem README.md để chạy lại. Nghiên cứu có 26 bộ phân loại, 6 bộ hiệu chuẩn, 14 bộ cũ, 6 bộ bổ sung. Mỗi bộ sinh 60 lô do 3 họ mô hình × 2 chế độ × 10 phân hoạch. Mỗi lô chọn 128 bất đồng lớn nhất theo bình phương L2. Dùng chung dự báo và đồng hồ ngẫu nhiên theo cặp.

| Panel | Tên bộ |
|---|---|
| cal | Banknote, Spambase, QSAR Biodeg, WDBC, Car, Tic-Tac-Toe |
| legacy | Ionosphere, German, Vehicle, Segment, Vowel, Pendigits, Optdigits, Letter, Soybean, CMC, Ecoli, Mushroom, Nursery, Hypothyroid |
| new | Anneal, Splice, Vote, Haberman, Wine Quality Red, Adult |

Xem data/ADAPTIVE.md. Loại ID Splice trước khi mã hóa. Adult lấy 8.192 dòng, seed 1201. Dùng biến phân lớp danh định cho điểm rượu. Tách theo nhóm đặc trưng trùng, riêng Vowel theo người nói. V11 dùng F trên 1/8 nhóm và C trên nửa đầu (up) hoặc trên số nhóm bằng F, tách khỏi F (peer). Trên nửa còn lại chọn lô không dùng nhãn. Giữ quy trình mã hóa danh mục theo dữ liệu công khai của V11. Chưa xử lý mọi nhóm tiềm ẩn như người viết chữ số. Không diễn giải hiệu quả lâm sàng, tín dụng hay chính trị.

Mỗi lần hỏi giải quyết xong một ca. G bằng tổng giảm nửa Brier còn lại chia cho 128. U = G − cT/128. c = 0,03 chính, 0,003 phụ. Giá là giả định theo đơn vị nửa Brier. T tính cả lượt đã trả phí sau đó không cập nhật. Lô bỏ qua có G = T = 0. Thống kê bất lợi dùng s > 0 và G ≤ 10⁻¹², hại dùng max(−G, 0) trên toàn bộ lượt. Định lý dùng G ≤ 0.

## 2. Hợp đồng toán học

Đọc chứng minh trong paper/paper.tex trang 2–4 của PDF. Mọi xác suất điều kiện phải dương trên các mẫu còn lại. Không được xem các nhãn tương lai, thời gian dư của đồng hồ hay lựa chọn lại seed từ điểm kết quả.

| ID | Phát biểu | Điều kiện để chấp nhận |
|---|---|---|
| T1 | Vốn tại tổng thật là martingale. Giữ P(cập nhật và G ≤ 0) ≤ 0,01 và E[max(−G,0)] ≤ 0,00005 | Nhân π/p ở mỗi lượt. Tử số hiệu chỉnh phải có kỳ vọng điều kiện bằng mẫu số tại tổng thật. Dừng hữu hạn và dùng cùng vốn cho mọi s |
| P1 | Ở lần rút cuối, cập nhật nếu và chỉ nếu p_i ≤ π_i exp(m_i(y)) | m_i phải được tính theo vốn tham chiếu tại lượt hiện tại, giữ các hiệu chỉnh cũ, h gồm 10⁻¹⁰ |
| T2 | Giả lập đúng phân phối chung trên các lượt phát hành gồm chỉ số cuối và tỷ lệ s bằng bộ lấy mẫu cố định nếu và chỉ nếu p_i B_i ≤ π_i cho mọi i | Điều kiện trên tiền tố, nhãn cố định, s xác định khi rút i. B là chỉ báo phát hành. Không khẳng định khớp chỉ số bị từ chối |
| P2 | Chuyển phần xác suất dư từ mẫu dự trữ sang mẫu có khoảng dư bằng chứng giữ xác suất phát hành không giảm | Kiểm từng nhãn có thể, không vượt trần nhỏ nhất trên các nhãn đã thành công. Không suy ra G luôn tăng |
| D1 | Với π cố định, nhân tử phụ không âm có trung bình điều kiện ≤ 1, xác suất qua cổng tối đa cho từng nhãn là min(1, exp(m_i(y))) | Bất đẳng thức Markov. UniformCoin đạt cận về tần suất trong lớp này. Không suy ra tối ưu U |

π là trọng số w chuẩn hóa trên phần còn lại. d_i là giảm nửa Brier khi thay hẳn, q_i = ||C_i−F_i||²/2. D_t và Q_t là tổng còn lại. nG = s[D_t+(1−s)Q_t]. V11 tính a = log vốn giả sử D_t = 0, L là tổng nghịch đảo của các mẫu số A trong paper. Cộng log(π/p) vào a. Đặt h = max(log 100, −1−log(0,0064 L)) + 10⁻¹⁰. Khi Q_t = 0, s = 1 nếu a ≥ h, bằng 0 nếu không. Ngoài ra lấy s lớn nhất trong [0,1] thỏa a + (1−s)LQ_t ≥ h, hoặc giữ nguyên nếu không đủ s tối thiểu. Kiểm định trước, xét fallback sau. Không áp dụng giới hạn trên cho các lần phát hành riêng lẻ hay luồng tương lai.

## 3. Đặc tả phần mềm

| Module | Trách nhiệm |
|---|---|
| pools, peer_fit, generate | Tách nhóm, fit, kiểm Brier và lưu 1.560 cặp |
| router, apply, decision, auditor, sim | Các thành phần tương thích V11. fit_route và select là tiền xử lý chung |
| prepare | Học dự báo E[log tử], E[d/b] và moment bậc hai. 64 cây, lá tối thiểu 72. Bỏ cả bộ đang xét khi hiệu chuẩn |
| race.cpp, study | Lấy mẫu không hoàn lại với đồng hồ mũ còn dư, cập nhật sau từng nhãn, tính π/p và các ablation |
| context, analysis | Gated WeightedBet, đối chiếu V11, bootstrap theo bộ dữ liệu, sign test |
| caps.cpp, retry | Thử trần xấp xỉ. make_retry chỉ dùng tạo mã nguồn một lần |
| margins.cpp, terminal, online | Tính trần chính xác từng lớp, tích phân chỉ số cuối và API NumPy |
| budget, diagnostic, transfer | So trần áp đặt, kiểm đồng xu và chuyển khối lượng sang mẫu còn cơ hội |
| verify, replicate24, summary, plot | Kiểm toán độc lập, tái tính, xuất bảng và hình |

### A. Cấu hình chính

Dùng 24 tổ hợp tích của λ ∈ {0,25, 0,5, 0,8, 1}, γ ∈ {0,5, 1, 2}, k ∈ {4,16}, và 4 đối chứng tĩnh. Chọn trên 160 thứ tự/lô hiệu chuẩn theo U cao nhất trong nhóm đạt biên rủi ro. Đánh giá 512 thứ tự trên hai panel. Bước live được chọn là λ = 0,25, γ = 2, k = 4. Bộ tĩnh chọn λ = 0,25 nên FrozenLearned trùng SameStatic.

```text
freeze V11 route and start decision
initialize w, eta, rho, cutoff and 128 independent exponential clocks
for each next draw until the cap:
    group items by predicted log numerator above or below batch mean
    compute residual means in each group from observed prefix, adding k zeroes
    compute L0 by appending a zero contrast to current prefix
    v = forecast_log + group_log_residual - gamma*L0*(forecast_gain + w*group_gain_residual)
    p = normalize(w * exp(clip(lambda*v, -1.5, 1.5)))
    draw index i with probability p, ask its label, append log(pi_i/p_i)
    if checkpoint then apply frozen V11 rule using corrected wealth
score unqueried remainder only after stopping
```

### B. Biến thể cuối lô

Giữ V11 đến trước truy vấn cuối ở ngân sách B ∈ {16,24,32,48,64}. Nếu đã dừng hoặc bỏ qua, kết quả giống hệt. Tuyệt đối không chọn ngân sách sau khi thấy nhãn. Không cho bộ lấy mẫu truy cập phần đuôi. Tính mọi lớp có thể từ dự báo công khai.

```text
for each remaining i and possible class y:
    compute a_i(y), L_i(y), h_i(y) under reference final draw
    m_i(y) = a_i(y)-h_i(y)+(1-s_min)*L_i(y)*(Q-q_i)
top_i = max_y m_i(y)
eligible = indices with -24 < top_i < -1e-8
if fewer than two eligible: return pi
p = copy(pi)
p[eligible] *= exp(top[eligible]-1e-8)
j = eligible index with smallest reduced p, ties use ascending original index
p[j] += sum(pi[eligible]-p[eligible])
sample once from p, append log(pi_i/p_i), ask label, apply release test
```

Bản PreserveRelease chuyển tối đa phần p_j−π_j sang các chỉ số đã có khả năng thành công. Tính dư địa bằng π_i nhân expm1 của biên nhỏ nhất trên các nhãn đã đủ chứng nhận, trừ 10⁻⁸ và chặn trong [0,10]. Phân bổ theo tỷ lệ dư địa. PreserveStep tính dư địa tại s = 1. CoinMatch và UniformCoin chỉ làm đối chứng chẩn đoán.

## 4. Smoke test và quyết định

| ID | Tiêu chí PASS |
|---|---|
| S01 | Hash đầu vào, code khóa và quyết định khớp. Không trùng nhóm train với nhóm chọn lô |
| S02 | 3.360 dòng V11 và Gated WeightedBet cũ khớp với sai số tuyệt đối ≤ 10⁻¹¹ |
| S03 | 3.888 trường hợp phân số cho kỳ vọng đúng 1 khi hiệu chỉnh. Bỏ hiệu chỉnh phải dựng được phản ví dụ |
| S04 | 3.328 đường kiểm lại, gồm biến thể yếu AllLooks. Thứ tự rút, điểm dừng và tỷ lệ khớp. Không đọc trùng, không vượt trần |
| S05 | 1.664 lưới biên và xác suất so với NumPy, sai số < 10⁻⁹. Brier trực tiếp sai < 10⁻¹⁰ |
| S06 | Tại lượt cuối mọi p > 0, tổng p bằng 1 trong 3×10⁻¹⁴. Không giảm khối lượng phát hành của DeadCap so với V11 |
| S07 | Vốn tại tổng thật thỏa cả hai bất đẳng thức khi G âm. Đối chiếu s của đường ban đầu ở mọi tiền tố chạm trần |
| S08 | DeadCap và CoinMatch sai khác < 10⁻¹¹ theo tiền tố. UniformCoin có xác suất phát hành ít nhất bằng DeadCap |
| S09 | PreserveRelease không mất nhãn từng đạt chứng nhận, p hợp lệ. Kiểm dư khối lượng thực tế |
| S10 | Tái tính 7.200 dòng trần 24 với atol 10⁻¹², không đổi hạt hoặc ngưỡng |

S01–S10 là kiểm tra kỹ thuật. Nếu có lỗi, giữ log, tìm nguyên nhân và chạy lại trước khi kết luận. Khi giao thức chỉ khác do hòa điểm, chốt đúng quy tắc hòa và kiểm cả hai phía. Thử nghiệm này đã phát hiện bộ kiểm NumPy dùng thứ tự khác C++ khi hai dự báo giống nhau. Đã đồng bộ thao tác chuyển phần tử cuối vào chỗ trống cho đường C++.

R01 là tiêu chí chính. Cận dưới bootstrap theo 6 bộ mới phải dương với cả V11 và FrozenLearned. Không vượt V11 quá 0,0005 về tỷ lệ bất lợi hoặc 0,00002 về mức âm. Muốn quy lợi ích cho nhãn phải vượt NoFeedback. Kết quả hiện tại chưa phân định. R02 là thăm dò ngân sách với 256 thứ tự mới và tổng theo xác suất ở lượt cuối. Chênh dương với V11 là tín hiệu có điều kiện. R03 kiểm CoinMatch và UniformCoin. Không tuyên bố lợi thế riêng của lấy mẫu nếu đối chứng tái tạo hoặc vượt kết quả. Giữ các kết quả tiêu cực và thử tiếp biến thể hợp lý, không thay bảng chính.
