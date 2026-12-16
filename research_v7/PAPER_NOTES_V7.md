# PAPER_NOTES_V7 — material for a paper: claims ↔ theorems ↔ code ↔ evidence (2026-12-16)

Working title: *Certified model updates under bounded distribution shift: expectile e-processes and clipped model menus.*
Status: evidence complete for the IID claims; temporal confirmation and novelty audit are the open items (§7).

## 1. Setting (notation used in code)
Deployed model F (trained on H). Update candidates c_k built from H+S only (never V). Validation V (labels used only to
certify), target/deployment T (used only to evaluate). Loss ℓ = Huber with δ = 1.345·MAD(y_S).
Per-unit gain D_i = ℓ(y_i, F(x_i)) − ℓ(y_i, c(x_i)) on V; deploy c only if a lower confidence bound of E_T[D] is > 0.
Harm = deployed and realised T gain < 0. Regime A: V from the deployment window (IID with T). Regime B: V from the past.

## 2. Contributions and where each is proved / implemented / tested
| # | Claim | Proof / statement | Code | Evidence |
|---|---|---|---|---|
| C1 | **Theorem X1.** inf over joint density ratios w with sup w ≤ Γ inf w of E[wD] = Γ-expectile e_Γ (level 1/(1+Γ)); covers covariate, label and concept shift with bounded ratio; dominates the Grüss penalty (μ−κ_G ≤ e_Γ ≤ μ); e_Γ ≈ μ − (Γ−1)/2·E|D−μ| | `research_v6/RESEARCH_DIRECTIONS_V7.md` §1.1 (full proof) | `common/xcs.py: expectile, expectile_weighted` | X1-01 LP = expectile, max rel. err 1.1e-14 / 2000 instances; X1-05 dominance 10 000/10 000 |
| C2 | **Theorem X2.** Betting e-process on z(θ) = ((D−θ)₊ − Γ(θ−D)₊)/(Γ(B+θ)) gives an anytime-valid lower CS for e_Γ; monotone in θ → bisection; Γ = 1 recovers the mean CS | same file §1.2 | `common/xcs.py: _z, _log_e, expectile_lower_cs_batch` (λ grid .05–1, uniform mixture, 48 bisections) | X1-02 Γ=1 bit-identical 1000/1000; X1-03 monotone 11 000/11 000; X1-04 coverage ≤ 14/2000 misses per (law, Γ) cell |
| C3 | **SABER-X**: V6 SABER pipeline with the Grüss penalty replaced by the Γ_j-expectile CS per bin (Γ_j = exp(L_w h_j)) | §1 + `protocol/global_config.json` | `saberx/certificate_x.py: certify_x` | X1-06 Γ=1 == V6 1000/1000; X2: null FC 0/32 000, tilt power 1.000/.989 at L_w .25/.5 (V6 0); X3: bike/wind 40/40 temporal units certified, 0 harm (V6 0/40) |
| C4 | **Breakdown radius Γ\***: largest Γ on a pre-registered grid with LCB > 0 (Bonferroni over grid) — a sensitivity output instead of a binary decision | §1.3 | `certificate_x.py: gamma_star` | X1-07 LCB non-increasing in Γ; X3: bike Γ\* = 10, wind 1.25–1.5, IID 0 |
| C5 | **Theorem M1 (CMM).** K candidates built without V, Bonferroni α/K CS each, deploy argmax LCB among LCB > 0 → P(harm) ≤ α in regime A | §2.2 (proof: simultaneous coverage + Ville) | `saberx/cmm.py: cmm, clip_cand` | X1-08 0/2000 misses; X3 0/100 harm; X4 0/40 |
| C6 | **Clipped menus (new, X5/X6).** Clip each candidate to F ± M with M = q-quantile of \|c−F\| on S (q ∈ {.995,.95,.90,.75}), menu of all (candidate, q) with α/(4K). Validity: M is fixed before V, so each clipped c is a legitimate V-independent candidate; Huber is δ-Lipschitz in the prediction ⇒ \|D\| ≤ δ·M = B (exact range for the CS). Power (empirical; formal width analysis open, §7.5): range-based bounds pay ≈ B·sqrt(2 log(K/α)/n) in the worst case and the betting CS only partly adapts to variance; on real tasks B/sd(D) = 8–72 and the deploy gain grows with B/sd (naval 71.5: 0 → 10/10), so shrinking M by 3–10× outweighs the extra log 4 | this file (the lemma is two lines; write it out in the paper) | `experiments/x5_variants.py: real_unit` (clip loop), `bet_lower` | X5 regime A deploys 46 → 84 (menu) /120, harm 0; **X6 fresh tasks, locked: 19 → 28/40, captured .451 → .653, harm 0/40; H6a/b/c CONFIRMED** |
| C7 | **Impossibility N1.** Without target labels no certificate has power > α against arbitrary concept shift (construct T′ with y = F(x)) ⇒ two regimes; regime B only admits sensitivity analysis | §4 (proof) | – | X2 concept drift .8: FC 2000/2000 for both V6 and SABER-X (as predicted); Γ\* = 1.5 flags fragility |

## 2b. Lemma C6 (clipped candidates) — statement and proof
**Lemma.** Let F and c be fixed (measurable w.r.t. H ∪ S only) and M > 0 a function of S only. Define
c_M(x) = F(x) + clip(c(x) − F(x), −M, M). For Huber loss ℓ_δ, D_i = ℓ_δ(y_i, F(x_i)) − ℓ_δ(y_i, c_M(x_i)) satisfies
|D_i| ≤ δ·M =: B almost surely. Hence for any finite grid Q of quantile levels and K candidates, the K·|Q| clipped
candidates are V-independent with known ranges, and Theorem M1 with level α/(K·|Q|) gives P(harm) ≤ α in regime A.
**Proof.** ℓ_δ(y, ·) is δ-Lipschitz (its derivative ψ_δ is bounded by δ), so |D_i| ≤ δ·|c_M(x_i) − F(x_i)| ≤ δM.
M and c_M are fixed before V is touched, so on V the D_i are i.i.d. (regime A) with range [−B, B]; apply the
betting CS to each (k, q) at α/(K|Q|) and the union bound (Bonferroni) + Ville as in M1. ∎
Remarks: (i) clipping never moves c_M farther from F than c, so the clipped candidate is also "safer" pointwise;
(ii) selection by max LCB among the K|Q| candidates is covered because the guarantee is simultaneous;
(iii) choosing q on V (not done) would break validity — in X5/X6 the grid is fixed in the protocol.
Code: `clip_cand(F_x, c_x, M)` in `saberx/cmm.py`; B = d·Mc in `experiments/x5_variants.py`.

## 3. Main tables for the paper (numbers copied from committed verdict/summary files)
- T1 Synthetic (X2, `results/X2-SYNTH/REPORT.md`): FC and power of V6 vs SABER-X per design family.
- T2 Dev replay (X3, `results/X3-DEV/REPORT.md`): certificates per task × L_w; Γ\*; CMM variants (betting, PrPl-EB, cv,
  t-test with its 1 harm as the cautionary baseline, probe); naive retraining harms (recent_only_S 60/60 IID,
  recency_weighted_HS 18/20 bike, retrain_HS 13/20 bike) — motivates certification.
- T3 Fresh confirmation: X4 (base CMM, 4 tasks) and X6 (clipped menus, 4 more tasks) — deploy/harm/captured per task.
- T4 Ablation of power fixes (X5 regime A + X6): clip level, menu, fixed sequence, split-V, fh_eb, control variate.
- T5 Coverage of every CS used (X1-04, X1-08..10, X5-COV 15 cells × 1000 reps, all CP lower ≤ .025).
- Figure ideas: (a) e_Γ vs Grüss bound vs Γ (X1b approximation); (b) deploy rate vs B/sd(D) per task, base vs menu
  (naval 71.5 is the extreme point); (c) Γ\*-vs-gain curve per task (J-02).

## 4. Related work to cite (audit X0-04 = PARTIAL_PASS: novelty is the combination, not the parts)
Delbaen 2013 and Bellini–Klar–Müller–Rosazza Gianin 2014 (expectile duality); Tan 2006, Dorn & Guo 2022 (marginal
sensitivity model, sharp bounds); Casgrain, Larsson & Ziegel 2022/23 (sequential tests for elicitable functionals);
Choe & Ramdas 2021 (CS for forecast score differences); Waudby-Smith & Ramdas 2023 (betting CS, PrPl-EB);
Howard et al. 2021 (time-uniform CS); Ville 1939. Audited subset with what each covers: `results/X0-AUDIT/NOVELTY_MATRIX_V7.md`; the MSM/EB/time-uniform references come from `research_v6/RESEARCH_DIRECTIONS_V7.md` §1.2 and are not yet in that matrix (item §7.4).

## 5. Honest negatives to report (from STATUS/RECLASSIFICATION)
PrPl-EB, fixed-horizon EB and control variates are valid but weaker than betting (B-scaling); fixed sequence needs the
right order (temporal 10–12/20); split-V loses half of V; probe with 100–1000 target labels is MIXED on a benchmark
without real regime-B shift; pumadyn32nh: no method certifies (gain/SE ≈ 1.8); tight clip .75 can cost a little gain
when base already works (sarcos captured .95 → .88); concept drift is uncertifiable (N1).

## 6. Threats to validity
Dev tasks reused from V5/V6 (known); X5 is exploratory (variants chosen on dev, clip grid set after an X4 smoke) — the
fresh X6 confirmation addresses this for IID; X4 had 1 smoke unit before lock (disclosed); amendment X3-A1 (expected
unit count) before analysis; only 2 temporal tasks (bike, wind); harm CP upper bounds with 40 units are ≈ .07.

## 7. Before submission (open items → `NEXT_BATCH_IDEAS_V7.md`)
1. Temporal confirmation on untouched temporal data (J-06) — currently NOT_RUN.
2. A benchmark with real regime-B (concept) drift to evaluate probes and Γ\* (J-10).
3. Finer clip grid / principled clip choice (J-07), data-driven fixed-sequence order (J-08), local clip (J-12).
4. Full prior-art pass on "clipped candidate + betting CS for model updates" (extend NOVELTY_MATRIX_V7).
5. Write the C6 lemma and the B/sd power argument formally (expected width of the betting CS vs sd).

## 8. Reproduce
`REPRODUCE_V7.md` (environment, data pins, commands, expected verdicts, `tools/repro_check_v7.py`: 14/14 identical).
