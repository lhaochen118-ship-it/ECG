# C0-03 — Prior-art kill audit (full text, nearest papers)

Method: full texts were fetched (PDF -> text) and the theorem statements read, not abstracts. For each paper: what it
proves, under which assumptions, and whether it already contains a VECTOR result (T1–T15). Verdict rule (package):
an unresolved theorem duplicate => REDESIGN.

| # | Paper (full text read) | What it proves | Overlap with VECTOR | Kill? |
|---|---|---|---|---|
| 1 | Armstrong & Kolesár, *Optimal inference in a class of regression models*, Econometrica 2018 | honest fixed-length CI for ONE linear functional of a regression function in a convex (e.g. Lipschitz / bounded-norm) class; Gaussian errors with known variance; linear estimators with worst-case bias + noise; minimax optimality | the bias+noise decomposition of a linear estimator over a convex class (our T2/T8 per direction) is theirs | no: single functional, no simultaneous continuum of directions, no deploy decision, Gaussian known variance |
| 2 | Hirshberg & Wager, *Augmented minimax linear estimation* (AoS 2021) | asymptotically efficient estimation of a linear functional with minimax balancing weights | colopt W (T8) is an AML-type weight | no: asymptotic, one functional |
| 3 | Hirshberg, Maleki & Zubizarreta, *Minimax linear estimation of the retargeted mean* | ridge-type minimax weights for a target-population mean under covariate shift (their Lemma 1 = ridge form), asymptotic normality, overlap through a bounded ratio | our ridge W in T2/T14 is this construction | no: one functional (mean), asymptotic, no improvement certificate |
| 4 | Hsu, Kakade & Zhang, *A tail inequality for quadratic forms of subgaussian random vectors* (ECP 2012), Thm 1 | ||A x||^2 tail for sub-Gaussian x | T3 is a quadratic-form tail; our T3* (Chernoff over lambda) is shown in theorems.md to be at least as tight as HKZ for the rank-k projection at our alpha | not novel as a lemma (cited); used as a tool |
| 5 | Khan, Saveski & Ugander, *Off-policy evaluation beyond overlap: sharp partial identification under smoothness* (ICML 2024) | Lipschitz-class sharp bounds by LP, consistency (Thm 4.1, 4.5), minimax lower bound (Thm 5.2) for no-overlap OPE | T7 (no-overlap identification) is in the same spirit | no: asymptotic estimation of bounds, no finite-sample improvement certificate |
| 6 | Almeida et al., *High probability risk control under covariate shift* (COPA 2025) | weighted Learn-then-Test with KNOWN weights (Thm 7), WSR betting p-values (Thm 8), finite parameter grid, requires absolute continuity | this is our `wltt` comparator | no: needs known ratio and overlap; finite grid |
| 7 | Ghavamzadeh, Petrik & Chow, *Safe policy improvement by minimizing robust baseline regret* (NeurIPS 2016) | robust-baseline-regret policy with fallback to baseline; NP-hard in MDPs | deploy-or-fallback logic (T4/T6 spirit) | no: MDP model uncertainty sets, no statistical certificate on a continuum |
| 8 | Zhang, Xie & Zhang, arXiv 2608.14025 (abstract level only: full text not retrievable offline) | asymptotic model averaging under covariate shift with an estimated ratio | model averaging over candidates (our a) | no: asymptotic optimality, not a finite-sample certificate |

## Components not found in the read literature (claimed only as a combination, cautiously)
1. A **simultaneous** finite-sample lower bound over the continuous capped simplex of mixture directions a, with
   the noise term uniform over a (T3/T3*, coord, ray/ray2 geometries), combined with deterministic structural bias
   (T2) and an exact quadratic term (T1), giving a deploy-if-positive rule with a fallback and a T6 utility bound.
2. Joint K-functional quadratic objective solved as a concave program with the closed-form T13 ray.
Both are combinations of known tools (AK/HMZ linear-weight bias+noise, sub-Gaussian quadratic forms, union bounds).
**Verdict: no unresolved theorem duplicate (PASS for C0-03), novelty is incremental (combination + simultaneity);
T12 (rate separation vs per-bin/LTT methods) remains OPEN and is the only route to a paper-level claim.**
