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

(More ideas are added after the W2/W3 results.)
