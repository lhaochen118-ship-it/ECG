# X5-VARIANTS — report (EXPLORATORY, D-033; protocol locked before the full run, commit eedd14f)

Why: under the D-033 ladder (OPS_RULES_V7.md), V7 directions that came out *mildly negative* must be retried with
variants or other setups before any verdict. Mildly negative in V7: E1 PrPl-EB CS (weaker than betting), E2 control
variate (weaker), E3 probe (2/10 bike, 0/10 wind), P-X3 low IID power of CMM-betting (12/60 deploys).
Units: 100 X3 dev units (bit-identical pipeline, `sanity_base_eq_X3` = PASS, 0/100 mismatches), 40 units on the X4 tasks
(**second use** of those tasks — not a fresh confirmation; X6-FRESH is the fresh test), 15 coverage cells × 1000 reps.
Runtime ≈ 1 h on 4 local CPUs (qsar_tid_11 dominates).

## Verdicts (verdict_full.json)
`base_betting` REFERENCE; `clip75_betting` STRONG_POS; `clip90_betting` STRONG_POS; `clip95_betting` STRONG_POS; `coverage_all` PASS; `cv_alloc` MILD_NEG; `cv_beta.5` MILD_NEG; `fh_eb` MILD_NEG; `fixseq_betting` MILD_NEG; `fixseq_clip90` STRONG_POS; `fixseq_fh_eb` MILD_NEG; `menu_clips` STRONG_POS; `probe1000_and` MIXED; `probe1000_only` MIXED; `probe300_and` MIXED; `probe300_only` MIXED; `sanity_base_eq_X3` PASS (0/100 mismatches); `split_betting` MILD_NEG; `split_menu` STRONG_POS; `units` PASS (155/155 ok).
Count (16 variants): 6 STRONG_POS, 4 MIXED (probe), 6 MILD_NEG, 0 FAIL; checks 3/3 PASS.

## Code review that motivated the variants (no bug found)
* PrPl-EB (WSR 2023 Thm 2 / eq. 13) and the control-variate formula in `saberx/cmm.py` were re-derived line by line:
  correct. Coverage of every new CS re-checked here (table below): all cells CP lower ≤ .025.
* The power loss is structural: on real tasks the clipping range B = δ·M (M = .995 quantile of |c−F| on S) is
  **9–38× sd(D)** (median per task, retrain_HS: physiochem 9.3, house 10.6, qsar 11.8, wind 12, california 14.7,
  superconductivity 16.5, employee 17.2, moneyball 18.0, diamonds 18.2, cpu 21.8, bike 30–31, grid 38.4). A
  betting/EB CS can only bet λ ≤ 1 relative to B, so the width scales like B·sqrt(log(1/α)/n) instead of sd·sqrt(...).
  ⇒ variants that shrink B (tighter clip of the candidate toward F) or spend α better (fixed sequence, split).

## Results (regime A = E3b + IID-dev + X4, 120 units; harm = deployed and T gain < 0)
| selector | deploy /120 | harm | harm CP up | captured | verdict |
|---|---|---|---|---|---|
| base_betting (X3 CMM) | 46 | 0 | .025 | .337 | REFERENCE |
| clip95_betting | 68 | 1 | .039 | .502 | STRONG_POS |
| clip90_betting | 74 | 0 | .025 | .561 | STRONG_POS |
| clip75_betting | **89** | 0 | .025 | **.635** | STRONG_POS |
| menu_clips (4 clips, α/4K) | 84 | 0 | .025 | .624 | STRONG_POS |
| fixseq_clip90 | 70 | 0 | .025 | .533 | STRONG_POS |
| split_menu | 71 | 0 | .025 | .508 | STRONG_POS |
| fixseq_betting | 39 | 0 | .025 | .291 | MILD_NEG |
| split_betting | 30 | 0 | .025 | .234 | MILD_NEG |
| cv_beta.5 | 29 | 0 | .025 | .219 | MILD_NEG |
| fh_eb | 24 | 0 | .025 | .188 | MILD_NEG |
| fixseq_fh_eb | 24 | 0 | .025 | .179 | MILD_NEG |
| cv_alloc | 20 | 0 | .025 | .151 | MILD_NEG |

By group (deploy/n, captured):
| selector | E3 (regime B) | E3b | IID-dev /60 | X4 /40 (2nd use) |
|---|---|---|---|---|
| base_betting | 20/20 .906 | 20/20 .894 | 12 .151 | 14 .327 |
| clip75 | 20 .917 | 20 .931 | 34 .437 | 35 .775 |
| clip90 | 20 .933 | 20 .938 | 22 .316 | 32 .729 |
| menu_clips | 20 .935 | 20 .954 | 30 .404 | 34 .777 |
| fixseq_clip90 | 12 .527 | 10 .439 | 25 .385 | 35 .793 |
| split_menu | 20 .933 | 19 .892 | 26 .329 | 26 .574 |
| fixseq_betting | 12 .517 | 10 .408 | 13 .192 | 16 .376 |
| fh_eb | 20 .906 | 20 .913 | 0 0 | 4 .099 |
| cv_alloc | 15 .686 | 17 .745 | 0 0 | 3 .074 |
| cv_beta.5 | 20 .912 | 20 .900 | 3 .034 | 6 .146 |
| probe300/1000 _only/_and | 12/20 ≈.57 | – | – | – |

Per task deployments (base → clip75 → menu_clips): california 5→8→7, diamonds 1→9→9, employee 1→8→8, house 0→2→1,
moneyball 0→0→0, qsar 5→7→5, cpu_activity 0→6→5, grid_stability 0→9→9, physiochem 9→10→10, superconductivity 5→10→10;
bike/wind (E3, E3b) 10/10 for all clip selectors.

The single harm: clip95_betting, IID employee_salaries seed 5, deployed retrain_HS@.95 with T gain −9 518 (oracle
+1.94e6, i.e. −0.5 % of the achievable gain; the V-estimate was positive). The same unit at clip .90/.75 gives
+1.30e6/+1.94e6. This is an ordinary α-level miss of a near-zero true gain, not a validity breach (harm CP upper .039).

Coverage (1000 reps per cell, α = .025, 5 laws × n ∈ {100,1000,5000}): max misses per cell — bet 2 (skew n=100),
fh_eb 2 (skew 5000, unif 5000), cv_alloc 0, cv_beta5 1, fixseq_fwer 2; all CP lower ≤ .025 → `coverage_all` PASS.

## Interpretation
1. **Tight clipping is the fix for P-X3 (STRONG_POS, all four clip selectors).** Shrinking the candidate toward F at the
   .75–.90 quantile costs little gain (clip75 captured .635 vs oracle-any) and cuts B by ~3–10×, so the CS gains power:
   regime-A deploys 46 → 84–89 with harm 0–1/120. The clip level is fixed from S before V, so validity is untouched.
   menu_clips (α/4K) is the safe default (no need to pre-pick the clip). Caveat: the clip grid was chosen after the X4
   smoke, and X4 tasks are a second use → fresh confirmation X6-FRESH (locked, 4 untouched tasks).
2. **Fixed-sequence ordering helps only when the order is right.** retrain_HS first is ideal for IID/X4 (fixseq_clip90
   35/40 on X4) but wrong for temporal data, where recent_only_S is best → E3/E3b collapse to 10–12/20. A data-driven
   order (from S only, e.g. S-CV ranking) is the natural next variant (NEXT_BATCH J-08).
3. **Split-V selection** loses half of V: split_betting < base; split_menu recovers thanks to clipping but stays below
   menu_clips. MILD_NEG/second-best → keep as a robustness option only.
4. **fh_eb (fixed-horizon EB) and control variates remain weaker than betting** even after the variants (IID 0–3/60).
   Their bounds pay the same B-scaling; cv also pays the α split and the extra range (1+β)B. With clipped B they may
   become competitive → J-09 (fh_eb/cv on clipped menus). Not FAIL: valid, just less powerful.
5. **Probe (regime-B fix) with 300/1000 labels: MIXED.** 12/20 deployments with 0 harm; the probe-only rule is valid
   with m labels from M, but base_betting already deploys 20/20 in E3 with 0 harm on these two tasks (V and T happen to
   agree there), so the probe cannot beat it on this benchmark. Its value is in true regime-B shifts (concept drift),
   which this benchmark does not contain → J-05/J-10.
6. Nothing in X5 meets the FAIL rule; no code review for FAIL was triggered.
