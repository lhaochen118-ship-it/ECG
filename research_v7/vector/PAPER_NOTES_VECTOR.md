# VECTOR — paper notes (claims → theorem → code → evidence → limits)

Honest framing after W0–W3. VECTOR is a **valid, label-efficient certificate under declared structural shift**, with a
clear, quantified failure mode on real data. It is not (yet) a practical real-data update method. W4 was not run.

| claim | theorem / argument | code | evidence | status |
|---|---|---|---|---|
| Exact gain algebra: Δ_U(a) = 2a'b − a'Qa for clipped squared loss | T1 | `core/contrast.py` | A0 tests (W1 28/28) | proved + tested |
| LCB ≤ Δ on the joint event (bias R‖Ma‖ + ε terms + noise) | T2, T4 | `core/certificate.py` (`penalties`, `lcb`) | W2 G1 null CP ≤ .0076; E2E harmful 0 | proved + tested |
| Simultaneous noise ball T3; sharper T3\* (Chernoff over λ) | T3, T3\* | `core/noise_ball.py` (`c_t3`, `c_t3opt`) | W0 numeric: T3\* ≤ min(T3, HKZ), k ≤ 64 | proved (Gaussian integration + Fubini) |
| One-sided coord / ray / ray2 events | union bound; rank-one ray reduces to a scalar | `noise_ball.py`, `certificate.prepare` | A0 calibration tests; W2 | proved (one-sided suffices for safety) |
| Population adjustment | T5 (two-sided Hoeffding + union, range 1) | `population_terms` | valid, but dominates on real data (DIAG) | proved; **too conservative** |
| Regret bound for the ball geometries | T6 | – | V2-10 | proved for two-sided only |
| No-overlap identification / impossibility | T7, T10 | – | S3: ~100% harmful (expected) | T10 shown empirically; T7 constants open |
| Ridge-path weight optimisation (colopt) | T8 (within-class optimality) | `core/weights.py` | probe: colopt weak (M2 0) | weak; not claimed minimax |
| Closed-form ray optimum | T13 | `certificate.ray_optimum` | used in every proposal | proved |
| Restricted-class label separation vs local bins | T15 (spec) | W2 o1/j1 cells | G3 label reduction .5–.95 | sanity-level; T12 (novel separation) **OPEN** |
| Power gain over SABER / scalar / wLTT | empirical | `baselines/` | W2: M2 .708 vs SABER .089; M4 .999 vs 0; semi gap 1.0 vs 0 | supported (known-law) |
| Real dev utility | – | `experiments/w3_replay.py` | R3-03 0/8, R3-05 0/8 | **negative** |

## Possible paper storylines (choose after the next batch)
1. **"Certified mixture updates under structural shift"** (methods + theory).
   - Contributions: T3\*, the one-sided geometries, T13, the joint continuous certificate, and the empirical power
     separation from binwise and scalar certificates.
   - Needs: T12 proved, or an honest narrowing to T15 plus the empirical evidence.
   - Real data must be presented as a limitation, or fixed with an EB population bound or a batch-mode certificate.
2. **"When does pooling across a continuous candidate family pay?"** (analysis).
   - Lower and upper bounds in aligned vs non-aligned directions (T7/T12).
   - W2 M2 (non-aligned) vs M3/M4 (aligned) as the empirical picture.
3. **Negative-results appendix.**
   - The population (U iid) claim is uninformative at realistic m when it uses range bounds; IID real tasks show no
     certifiable gain.
   - This dovetails with the V5–V7 finding that certificates rarely beat cheap retraining on IID data.

## Reviewer-question answers available now
- *Why not AML + safe stacking?* AML covers one functional, asymptotically. VECTOR is finite-sample and simultaneous over
  a continuum, with deploy-if-positive. Without T12 this is an engineering distinction, not a theorem.
- *Strong retraining?* It wins on the real IID dev tasks (tiny gains, uncertified). Report it.
- *Fair comparators?* The INFO table in `baselines/comparators.py`. Comparators get within-bin population means without
  batch adjustment, which is favourable to them.
- *Seeds as replicates?* Real-data inference is per task, never pooled over seeds.

## Missing before submission
- T12 proof or narrowing.
- A W4 confirmation on ≥ 12 fresh families (owner input needed).
- EB / variance-adaptive T5 plus a variance-certified σ.
- A batch-mode real-data protocol.
- M2 power ≥ .8 at n_V = 500.
