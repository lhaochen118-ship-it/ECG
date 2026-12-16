# ECG V7 — positive findings (2026-12-16; chi tiết research_v7/FINAL_REPORT_V7.md)
- V7-P1: Định lý X1 (LP trên lớp tỉ số mật độ Γ = Γ-expectile) đúng số học tới 1.1e-14; e-process expectile phủ anytime (miss ≤ .007 ở α .025).
- V7-P2: SABER-X (expectile thay Grüss) power tilt khai báo 0 → 1.000/.989; 0/32 000 FC null; L_w = 0 trùng V6.
- V7-P3: Dữ liệu thật: SABER-X chứng nhận bike/wind 40/40 unit temporal (V6 0/40), 0 hại.
- V7-P4: CMM-betting 0 hại trên 100 unit dev + 40 unit xác nhận OpenML mới; E3b lấy 92.5% gain oracle.
- V7-P5: Γ* phân biệt độ bền: bike 10, wind 1.25–1.5, IID 0.
- V7-P6 (X5, khám phá): clip chặt ứng viên về F (.75–.90 quantile |c−F| trên S) hoặc menu nhiều mức clip (α/4K) sửa power
  IID của CMM: vùng A triển khai 46 → 84–89 /120, captured .337 → .62–.64, hại 0–1/120 (1 hại = −0.5% oracle, α-miss).
  Nguyên nhân gốc: B/sd(D) = 9–38 trên task thật; CS betting cược tối đa λ = 1 theo B. Coverage mọi CS mới PASS.
- V7-P7 (X6, xác nhận khoá trước, 4 task CTR23 mới): menu_clips 28/40 triển khai (captured .653) vs base 19/40 (.451),
  clip75 30/40, fixseq_clip90 27/40; 0 hại / 40 ở mọi selector; naval (B/sd 71.5) base 0/10 → clip75 10/10. H6a/b/c CONFIRMED.
