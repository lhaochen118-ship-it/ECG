# Kết quả âm — ECG V6.0 SABER (2026-12-15)

Nguồn tổng: `research_v6/HANDOFF_V6.md`, `research_v6/FINAL_REPORT_V6.md`. Số liệu: `research_v6/results/*`.

### V6-S1-04 — SABER không có power khi có tilt bên trong bin
- **Bằng chứng:** tiltalt ở L_w ∈ {.25,.5,1}: 0–1/2000 chứng nhận, dù gain thật .1.
- **Lý do:** κ = B/2·(e^{L_w h}−1) lấy theo cận xấu nhất B nên nuốt hết gain.
- **Hướng sửa:** I-01, I-02, I-08. **Nguồn:** `research_v6/results/W2-SYNTH/REPORT.md`.

### V6-WLTT — Weighted LTT (grid scale) mất hiệu lực khi có tilt bên trong bin hoặc khi vượt L_w
- **Bằng chứng (chứng nhận sai):**
  - tiltnull L_w=1: 1991/2000; L_w=.5: 774/2000; L_w=.25: 105/2000.
  - beyond c=2 và c=4: 377/1000 và 368/1000.
  - SABER: 0 ở tất cả các design trên.
- **Hàm ý:** baseline prior-art gần nhất (Almeida weighted LTT) chỉ đúng khi trọng số chính xác. **Nguồn:** như trên.

### V6-S1-06 — Concept drift: mọi phương pháp chỉ dựa vào covariate đều chứng nhận sai
- **Bằng chứng:**
  - drift .8: SABER sai 1000/1000; WLTT sai 1000/1000.
  - drift .3: SABER 0 chứng nhận sai, nhưng LCB vượt giá trị thật 806/1000 lần và chọn scale có hại 165/1000 lần.
- **Ghi chú:** nằm ngoài giả thiết của định lý, đã khai báo trước. Đề xuất sentinel I-09.

### V6-S1-19 — Luật "0 chứng nhận" với G vô dụng nhưng khác 0 bị FAIL
- **Bằng chứng:** G≡.001, β=0: 2/2000 chứng nhận, chỉ xảy ra khi CS/mass miss. Tỉ lệ .001 ≤ α.
- **Kết luận:** FAIL theo luật khoá, nhưng không vi phạm định lý. Luật quá khắt khe → I-07.

### V6-W2-GATE — Gate W2 FAIL do luật mass_coverage không kiểm soát đa kiểm định
- **Bằng chứng:** 3/49 design có CP trên > .035, trong khi miss gộp chỉ .0211.
- **Phân tích:** ở tỉ lệ thật .022, P(≥1 design vượt ngưỡng) ≈ .98. Bài học giống V3-D3: luật gate phải tính đa kiểm định.

### V6-S1-16 — Phân bổ nhãn thích nghi không giúp
- **Bằng chứng:** trung vị số nhãn tới khi chứng nhận: adaptive 500 so với uniform 400 (hinoiseA); 400 so với 600 (onebin).
