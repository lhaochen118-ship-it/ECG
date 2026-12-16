# NEXT_BATCH_IDEAS — ideas to run together in the next batch (D-028: no need to ask; run as listed)

Each idea has: ID, motivation (observed result), proposed test, PASS criterion. Add new ideas at the end; never delete.

## I-01 Variance/range-adaptive shift penalty (replace κ = B/2·(e^{L_w h} − 1))
- **Motivation:** in the W3 dev smoke, bike E3/E3b with L_w=.25 gave NO_UPDATE, while L_w=0 certified with a large gain. κ is proportional to the
  worst-case bound B = δ·a·M_j, not to the real range of m(x). Outer bins of the F-score are wide (large h_j), so κ eats all of L.
- **Proposal:** T1 only needs m ∈ [m_lo, m_hi]. Use a *one-sided* Grüss version: |Cov(w,m)| ≤ ¼(b−a)(m_hi−m_lo), with
  [m_lo,m_hi] taken from an upper confidence bound on the conditional range, estimated from S (S only, independent of V).
  Alternatively use the "osc(m)" bound if m is Lipschitz in the F-score.
- **Test:** W2 S1-04/S1-05 repeated + W3 bike/wind with the new κ; compare power with the old κ.
- **PASS:** FC ≤ .06 in the tilt-null designs; certification rate on W3 ≥ +20 pp versus κ_old.

## I-02 Narrower bins at the edge of the F-score (finite h_j)
- **Motivation:** the h_j of the two edge bins (from the source min/max up to q.25/q.75) is much larger than the inner bins.
- **Proposal:** bins of equal *width* (not equal mass) on [q.01, q.99], with OOS bins taking the tails. Or split the outer bins.
- **PASS:** same as I-01.

## I-03 Exact without-replacement CS (T10) for finite offline V
- The current proof covers i.i.d./fresh draws. On real data V is a finite pool drawn in random order → a without-replacement betting CS
  (Waudby-Smith & Ramdas, finite population) would be tighter and more correct.

## I-04 Calibrated "L_w estimation" with δ_w
- Estimate an upper bound for L_w from independent unlabeled data (U_S^design vs U_T^design): a classifier gives log-ratio → Lipschitz
  UCB with δ_w = .005, α=.02, δ=.025 (total .05). Replaces a fixed L_w by assumption.

## I-05 Time-block e-process for temporal tasks
- V in E3b is shuffled within the deployment window (an exchangeability assumption). A block-martingale variant (each block = one
  observation, D = block mean) gives validity under within-block dependence.

## I-06 Combine SABER with recency-weighted retraining
- If W3 shows that recency-weighted retraining wins on temporal tasks: use F = recency-weighted LGB (H+S) as the frozen base and let SABER certify
  the local patch on top. The goal is a "safe layer" on the strongest baseline.


## I-07 Gate rules with multiplicity control (fixes W2 gate FAIL)
- **Motivation:** W2 mass_coverage_all applied a per-design rule (CP upper ≤ δ+.01) to 49 designs without correction. The pooled miss rate is .0211
  (CP upper .0218 < δ), yet at a true rate of .022 the chance that ≥1 design exceeds the threshold is ≈ .98 → the gate FAILs because of the test design.
- **Proposal:** future protocols use (a) a pooled CP over all designs + (b) a per-design Bonferroni CP (α_gate/|designs|) or Holm.
  Apply the same to "0 certificates" rules (S1-19): replace them with "false-cert CP upper ≤ α" when G is useless but non-zero.
- **PASS:** a protocol-only change; lock it before the next batch.

## I-08 Within-bin tilt: estimate the within-bin w directly (SABER-W)
- **Motivation:** S1-04 tilt alternatives: SABER power 0 (κ too large); WLTT-grid has 99.6% false certs (invalid).
- **Proposal:** each bin keeps a support gate but adds a within-bin importance weight estimated on unlabeled U_S/U_T (cross-fit), with a
  *clipped* weighted betting CS plus an e-value budget for the weight error (δ_w). It sits between SABER (worst-case κ) and WLTT (trusts the weights).
- **Test:** S1-04, S1-05, S1-06 + W3. **PASS:** FC ≤ .06 on tiltnull/beyond; power ≥ .5 on tiltalt_Lw.5.

## I-09 Concept-drift sentinel (S1-06)
- **Motivation:** drift .8 → 100% false certificates for every covariate-shift method; drift .3 → LCB > truth 81%.
- **Proposal:** a small labelled sample from T (U_T^probe, 50–100 labels) and a two-sample e-test of P(y|x) residuals between V and the probe;
  if the e-value > 1/α_d → ABSTAIN. Budget α_d is taken from the .05 total.
- **PASS:** drift .8 FC ≤ .06; power loss ≤ 10 pp on S1-03/09/10.

## I-10 Hybrid WLTT/SABER switch when the patch is good everywhere
- **Motivation:** S1-12 (n=2000) WLTT-grid 1989 vs SABER 733; S1-14 B WLTT-grid 3086 vs SABER 1677 — with noisy labels a global patch is stronger.
- **Proposal:** add a "global bin" to the menu (one global scale for all active bins) with α split 50/50 between local and global; κ stays per bin.
- **PASS:** power ≥ max(SABER, WLTT-grid) − 5 pp on S1-03/09/10/12/14; FC as in W2.

## I-11 Label allocation: no further work
- S1-16: adaptive is not better than uniform (median 500 vs 400). Do NOT pursue unless a new design has strong bin heterogeneity.

## I-12 SABER has no power on real data at L_w=.25 (W3 screening) → make L_w data-driven or bin-narrow
- **Motivation:** W3 screening: SABER at L_w=.25 has 0 certificates on all 41 valid units; at L_w=0 it certifies 100% on bike and wind
  (gain 4.3e3 and .7) but 0 on the IID tasks, where WLTT/LTT_global deploy on california/diamonds.
- **Proposal:** (a) run I-04 (estimate the L_w UCB from unlabeled U_S vs U_T); in IID that gives L_w ≈ 0 → κ ≈ 0;
  (b) quantile-based h_j on the F-score is too large for heavy-tailed y → define the metric on the *rank* of F(x) (h_j = .25 mass),
  so that L_w is in units of rank and does not depend on the range of y.
- **PASS:** certification on ≥ 3/8 W3 tasks with FC in W2 unchanged.

## I-13 α spread too thin (4 bins × 4 scales) on IID tasks
- **Motivation:** at L_w=0 SABER certifies 0 on 6 IID tasks; the single-hypothesis LTT_global deploys on 2/6.
- **Proposal:** a hierarchical α: first test the global scale (α/2), then the bins (α/2 split); or a sequential closed test (fixed-sequence over scales a=.25→1).

---
## Cập nhật 2026-12-16 (sau chẩn đoán D1/D2, `diagnostics/README.md`; đề xuất đầy đủ: `RESEARCH_DIRECTIONS_V7.md`)
Trạng thái ý tưởng cũ (không xoá):
- **I-01/I-02 → SUPERSEDED bởi I-14.** Cận expectile sắc và trội mọi cận Grüss.
- **I-04 → REJECTED.** D1: AUC .50 mà Γ̂ plug-in vẫn 3–10 → thay bằng I-15 (Γ*).
- **I-11 → giữ kết luận "không làm".**
- **I-13 → thay bằng phân bổ α phân tầng trong I-16.**

## I-14 SABER-X: e-process expectile (thay κ Grüss) — ƯU TIÊN 1
- **Định lý X1:** inf_{w∈𝒲_Γ} E[wD] = expectile mức 1/(1+Γ) của D, áp dụng cho cả shift joint (x,y).
- **Định lý X2:** CS anytime bằng betting trên Z(θ) = (D−θ)_+ − Γ(θ−D)_+.
- **Bằng chứng D1:** penalty nhỏ hơn Grüss 15–200×; Γ* của bike tăng từ 1.27 lên 23.7.
- **PASS:** P-X1, P-X2 (RESEARCH_DIRECTIONS_V7 §1.4).

## I-15 Báo bán kính phá vỡ Γ* thay cho L_w cố định (sensitivity analysis)

## I-16 Certified Model Menu (CMM): chứng nhận retrain/recency/patch xây từ H+S, chọn max-LCB — ƯU TIÊN 1
- **Bằng chứng D2:**
  - Ứng viên được chứng nhận mà có hại: 1/38. Không chứng nhận mà có hại: 34/55.
  - Temporal lấy 68–100% gain oracle; IID chỉ triển khai 1/15 unit.

## I-17 Kiểm toán hiệu quả CS (λ-grid vs PrPl-EB vs hedged vs t-test) trên các dòng D đã lưu — rẻ, làm trước

## I-18 Biến kiểm soát / PPI với U_T không nhãn ở chế độ A (E_T D = E_{U_T} g + E_V[D−g])

## I-19 Định lý bất khả N1 + đóng khung hai chế độ (A: hợp lệ theo thiết kế; B: sensitivity) — viết vào báo cáo cuối

## I-20 Metric quyết định với δ Huber đăng ký trước theo miền ứng dụng (tránh đuôi nặng do δ = 1.345·MAD)
