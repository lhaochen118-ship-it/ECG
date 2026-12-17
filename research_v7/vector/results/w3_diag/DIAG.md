# W3 post-hoc diagnostic — why the VECTOR primary never deploys on real data

**Status: POST-HOC, not registered, run 2026-12-17 after the W3 full read.** It changes no verdict. It only explains R3-03.
- Script: `diag_lcb.py`. Raw output: `diag.json`, `diag_stdout.txt`.
- Scope: seeds 0–2 of the 10 real design-tasks (30 units).
- Arm: the primary (population mode, coord geometry, R = 2‖θ_S‖, ε_S = ε_T = .02, σ = .5, α .04 + δ .01).
- Method: for each single-candidate direction e_k, the lower bound is split into its terms at the T13 ray step and at t = 1. The table shows the candidate with the largest plug-in gain.

| design-task | m = |M| | best plug-in 2a'b̂ − a'Qa | 2R‖Ma‖ | 2ε_S‖Wa‖₁ | 2ε_T‖Da‖₁/m | 2·noise | population 2t_b‖a‖₁ + t_Q‖a‖₁² | LCB |
|---|---|---|---|---|---|---|---|---|
| E3 bike (3 seeds) | 1286–1296 | .0073–.0093 | .003–.005 | .0024–.0029 | .0026–.0030 | .0040–.0050 | **.330–.331** | −.335 to −.337 |
| E3b bike | 1296 | .0076–.0088 | .0036–.0049 | .0027–.0029 | .0029–.0030 | .0045–.0051 | **.330** | −.336 to −.337 |
| E3 wind | 489–490 | .0006–.0007 | .0015–.0019 | .0010–.0013 | .0013–.0015 | .0026–.0032 | **.536–.537** | −.542 to −.544 |
| E3b wind | 488–490 | .0006–.0009 | .0011–.0025 | .0010–.0014 | .0013–.0015 | .0028–.0034 | **.536–.537** | −.542 to −.544 |
| 6 IID tasks | 44–4045 | **≤ 0 for every candidate** (at t = 1: −.00000 to −.0062) | – | – | – | – | – | 0 (a = 0) |

Population constants: t_b = sqrt(2 log(4K/δ)/m) and t_Q = sqrt(2 log(4K²/δ)/m).
- bike (m = 1296): t_b = .107, t_Q = .116.
- wind (m = 490): t_b = .174, t_Q = .189.

## Findings
1. **IID tasks (6/10): VECTOR abstains correctly.** On V the estimated gain of every candidate is ≤ 0. The oracle TE gains there are also tiny (≤ .0004, from the W3 full table), so no method could certify them at these n. The comparison that fails R3-05 there is against *unconditional* retrain_HS, whose median TE gain is a positive .00003–.0004. An uncertified method gets that for free, while a certificate at α = .05 cannot.
2. **Temporal tasks (bike, wind): the population term is the sole blocker.** It is 35–45× the best plug-in gain on bike and 600–900× on wind. It is also about 25× the sum of all other penalties. The structural terms (R, ε, noise) total about .013–.015 on bike, which is comparable to the plug-in gain of .009. That is why batch mode deploys with a shortened step (gain about .0035, roughly ⅓ of the best candidate's .0103).
3. **Order of magnitude.** The population terms scale as range × sqrt(log(K/δ)/m) with range = 1 on the [0,1] scale. Bringing 2t_b below .005 would need m of roughly 2.4·10⁶. A variance-adaptive bound is therefore *necessary* for population mode. The range-scaled bound (vecb_clip_pop) uses M_k = q.995|d_k|, which is only about .35–.40 on bike and .12–.19 on wind (measured, W3 full `w3b.Mk`). That shrinks t_b only about 2.5–8×, and it still never deployed. An empirical-Bernstein bound scales with sd(d_k) ≤ M_k; sd was not measured here, so measure it first.
4. **Not a code defect.**
   - The terms recompute exactly from `certificate.penalties` and `population_terms`.
   - The same pipeline certifies on semi-synthetic real covariates (power 1.0).
   - This is a method or calibration limitation of T5 as specified.

## Implication for the next design (see NEXT_BATCH_VECTOR.md items 1–3)
- Replace T5's range-Hoeffding with an empirical-Bernstein (or betting) bound on b and Q, computed on M covariates only (no labels, so it is still feature-only).
- Use a variance-based σ certificate instead of σ = .5.
- Even a 10× shrink (population penalty .33 → .033) stays above the bike plug-in gain of .009, so population mode remains hard at m ≈ 1300. A batch-mode certificate for the deployed batch is the realistic primary.
