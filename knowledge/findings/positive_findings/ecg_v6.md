# Kết quả dương — ECG V6.0 SABER (2026-12-15)

Nguồn: `research_v6/HANDOFF_V6.md`, `research_v6/results/*`.

### V6-W1 — Cài đặt SABER đúng: 20/20 test tính đúng đắn PASS ở full
- Hằng đẳng thức Huber, κ Grüss và Z ≥ −1: 0/1e6 vi phạm.
- Anytime crossing ≤ .0196. Phủ đồng thời .9996. Phủ mass .980.
- LP tham lam = HiGHS. Predictor ở bin không kích hoạt = F bit-for-bit.

### V6-VALID — Hợp lệ trong vùng định lý
- Mọi null của W2: chứng nhận sai ≤ 2/5000 (CP trên ≤ .0015, α=.025).
- Phủ CS đồng thời ≥ .999. Bin bị support-off không bao giờ thay đổi.
- Anytime FC 11–12/5000.

### V6-S1-14 — SABER mạnh hơn hẳn S_pointwise (ý tưởng gốc support-aware)
- S_pointwise: 0/5000 chứng nhận ở mọi n.
- SABER A: 3282 / 4941 / 5000 / 5000 (n = 500 / 1000 / 2000 / 5000). Trung vị ≈ 335 nhãn tới khi chứng nhận.
- SABER B: 4895/5000 ở n=5000 (trung vị 1970 nhãn).

### V6-S1-10 — Patch cục bộ thắng patch toàn cục khi gain có dấu trộn
- SABER 1863 / 2000 / 2000 chứng nhận; 0 chọn scale có hại.
- WLTT 0–2; WLTT-grid 13–86, vì patch toàn cục có gain thật âm (−.0875).

### V6-S1-11 — Ít nhãn, phương sai thấp
- n=500: SABER 2000/2000, V5 global 686, EB fixed 15.

### V6-S1-03 / S1-09 — Tỉ lệ mật độ 17, chỉ một bin có ích
- S1-03 ở n=500: SABER 2000 so với WLTT-grid 81.
- S1-09 ở n=500: 837 so với 1059 (WLTT-grid nhỉnh hơn khi chỉ có 1 bin).
