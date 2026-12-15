# W2-SYNTH full — report (V6.0 SABER, synthetic, exact truth)

**Run.** Level full, 2000–5000 reps per design (S1-05/06 use 1000). Seed 61_000_000. 4 local workers, about 3.8 h. 0 failed units.
Raw data: `raw/full/W2-SYNTH.jsonl`. Summaries: `summary_full.json` and `verdict_full.json` (analysis.py was locked before the run; LOCK.json covers amendment W2-A1).

## Verdicts (locked rules)

| Test | Verdict | Key numbers (k/n) |
|---|---|---|
| S1-01 null (β=0, nullB) | PASS | False certificates: 0/5000 ×3 for null0; 1, 1, 0 /5000 for nullB (CP upper ≤ .0011) |
| S1-02 heteroskedastic null | PASS | 2, 1, 0 /5000 |
| S1-03 density ratio 17 | PASS | Alternative: SABER cert 2000/2000 at every n. WLTT 35 / 699 / 1665. WLTT-grid 81 / 1806 / 2000. S_pointwise 0. nullB false 1/2000 |
| S1-04 within-bin tilt | PASS (validity) | SABER false 0 in all tiltnull designs. **SABER power 0–1/2000 in tiltalt.** WLTT-grid false certs in tiltnull: 105 (Lw .25), 774 (.5), **1991/2000 (1.0)** |
| S1-05 beyond L_w (c=2,4) | REPORTED | SABER 0/1000 false. WLTT-grid **377 and 368 /1000 false** |
| S1-06 concept drift | REPORTED | drift .3: SABER false 0, but harmful selection 165/1000 and LCB violation 806/1000. drift .8: **SABER false 1000/1000** (outside the theorem, as declared). WLTT 1000/1000 false at both drifts |
| S1-07 support hole | PASS | Cert 2000 and 1999 /2000. False 0. Scale in the hole bin = 0 |
| S1-08 rare bin, mass m | PASS | q-coverage 1951–1965 /2000 (≤ .0245 miss). Screening FAIL overturned at full (see SCREENING_RESULT.md) |
| S1-09 single useful bin | PASS | Cert 837 / 2000 / 2000 (n=500/2000/5000). WLTT 112 / 994 / 1821 |
| S1-10 mixed bins | PASS | Cert 1863 / 2000 / 2000. Harmful selection 0. **WLTT 0–2, WLTT-grid 13–86** (global patch has negative true gain) |
| S1-11 low variance vs V5 / EB | REPORTED | n=500: SABER 2000, V5 686, EB 15. n=2000: 2000 / 1912 / 1555 |
| S1-12 high variance | PASS | nullB false 0. Alternative: n=2000 cert 733 (WLTT 1201, WLTT-grid 1989); n=5000 1979 |
| S1-13 interior optimum | PASS | Selection coverage 2000/2000. Mean scales .07 / .32 / .58 / .82 track the truth |
| S1-14 vs S_pointwise | PASS | S_pointwise 0/5000 everywhere. SABER A: 3282 / 4941 / 5000 / 5000. SABER B: 101 / 326 / 1677 / 4895. Median labels to certificate: A ≈ 335, B(5000) 1970; S_pointwise ∞ |
| S1-15 mass-set size | PASS | lcb_viol_on_cover 0 |
| S1-16 adaptive labelling | PASS | Adaptive null false 1/2000. Not better than uniform: median labels 500 vs 400 (A), 400 vs 600 (onebin) |
| S1-17 anytime FC | PASS | 12/5000 and 11/5000 ever-certified under the null |
| S1-18 J sweep | PASS | CS coverage ≥ .9995 for J ∈ {2,4,8,16} |
| **S1-19 useless G** | **FAIL** | G≡0: 0/2000. **G≡.001 (β=0): 2/2000 certificates** (rule = 0 certificates). Both happen only on CS/mass-set miss events (lcb_viol_on_cover 0/1938), so rate .001 ≤ α. This is a strict-rule failure, not a theorem violation |
| S1-20 naive α allocation | PASS | SABER false 1/2000. Naive α allocation (no division by J): 11/2000 |

**Count: 16 PASS, 3 REPORTED, 1 FAIL (S1-19).**

## W2 gate: FAIL (locked rule)

- 6 of 7 criteria pass: false_cert_all_nulls, cs_coverage_all, power80_in_3of4_moderate, s1_14_vs_pointwise, support_off_no_false_cert, no_failed_units.
- **mass_coverage_all fails.** Three of 49 designs have a CP upper bound on q-miss above δ+.01 = .035:
  - S1-19 G_tiny 60/2000
  - S1-10 mixed_n5000 55/2000
  - S1-06 drift .8 24/1000
- **Diagnosis (post hoc, rule NOT changed):**
  - Pooled over all designs, the q-miss is 3526/167000 = .0211 (CP upper .0218 < δ = .025).
  - The locked rule applies a per-design threshold to 49 designs without multiplicity control.
  - At true miss rate .022, the chance that at least one of 49 designs exceeds .035 is ≈ .98. At .020 it is ≈ .61.
  - So the gate criterion was mis-designed. The guarantee itself (miss ≤ δ) holds.
- **Decision:** W3-DEV is development (not confirmatory) and runs anyway; its verdicts carry the note "W2 gate FAIL (multiplicity artefact)".
- W4 confirmation stays blocked unless both gates pass under the locked rules → W4 = NOT_RUN unless W3 passes AND this is accepted by the project owner.

## Scientific findings

1. **Validity holds where the theorem applies.**
   - Every null false-certificate rate is ≤ .0004 (CP upper ≤ .0015), well under α = .025.
   - Simultaneous CS coverage is ≥ .999.
   - Support-off bins never move (a_inactive_nonzero 0 everywhere).
2. **WLTT (weighted-LTT, grid scale) is NOT valid under within-bin covariate tilt, or when L_w is exceeded.**
   - It gives 99.6% false certificates at tilt L_w=1 and 37% at c=2.
   - This is the central negative finding about the closest prior-art baseline.
3. **Biggest weakness of SABER: within-bin tilt alternatives give power 0.** The κ term (∝ B·(e^{L_w h}−1)) costs more than the true gain (.1). → Idea I-01 (adaptive κ / narrower bins).
4. **Out of theorem (concept drift .8) gives 100% false certificates.** Drift in P(y|x) is not detectable by any covariate-only method; the real-data risk is declared.
   - Drift .3 is more subtle: no false *certificate*, but the LCB exceeds the truth 81% of the time. Bin-level gains still hold.
5. **SABER is much more powerful than S_pointwise.** S_pointwise has power 0 in every design. At n=500 with low variance, SABER also beats V5 global (2000 vs 686) and EB fixed (15).
6. **WLTT beats SABER when the patch is good everywhere and labels are noisy** (S1-12 n=2000: 1989 vs 733; S1-14 B). SABER wins when the gain is local (S1-10) or labels are scarce (S1-03 n=500).
7. Adaptive label allocation gives no gain (S1-16).
