# W5 — findings (full, 10 seeds; DEVELOPMENT, second use of the W3 dev tasks)

Frozen analysis `analysis.py` on `raw/full/rows.jsonl` (132 units, 0 errors, 4 min 47 s locally on 4 cores).

## Verdicts (7 tests)
| test | result | value |
|---|---|---|
| W5-01 T5-EB lemma coverage | **PASS** | 0 misses / 16 000 draws (8 tasks × 2000), CP upper .0015 per task |
| W5-02 primary harm | **PASS** | 0 harmful (0 deployments) |
| W5-03 primary utility | **NEG** | 0 deployments on every design-task |
| W5-04 R3-03 replica | **NEG** | 0/8 |
| W5-05 secondary harm | **PASS** | 0 harmful among the 60 secondary-arm deployments (3 batch arms × 20 bike units) |
| W5-06 diagnostics | REPORTED | below |
| W5-07 reproduction | **PASS** | exact vs the W3 recheck 100/100; vs stored W3 (deploy same, |Δgain| ≤ 1e-6) 100/100 |

GATE_W5_VALID **PASS**, GATE_W5_UTILITY **FAIL**.

## Classes (registered D-033 rule) and interpretation
| arm | class | bike E3 / E3b median TE gain (deploys/harm) | note |
|---|---|---|---|
| vec5_eb_pop (primary) | NEG | 0 / 0 | the EB population term is 6–10× smaller than T5 but still blocks |
| vec5_eb_pop_sigS | NEG | 0 / 0 | the declared σ does not help: the population term is the binding one |
| vec5_bins_eb_pop | NEG | 0 / 0 | same |
| **vec5_bins_batch** | STRONG_POS* | **.00654 / .00725 (10/0, 10/0)** | about 2× the [1, d] φ; ≈ 65–70% of the best single candidate (.0103) |
| vec5_union_batch | STRONG_POS* | .00328 / .00288 (10/0, 10/0) | union is slightly below coord alone on bike |
| vec5_clip_batch | STRONG_POS* | .00358 / .00323 (10/0, 10/0) | = W3b (reproduced exactly) |

\*The two "design-tasks" are the same bike dataset under two split designs (E3 chronological, E3b same-window). The
registered rule counts them separately. Read STRONG_POS as "robust on bike across both designs, 0 harm", not as evidence
across datasets. On wind and all IID tasks no batch arm deploys: the batch ray margin is ≤ 0.

## Diagnostics (W5-06)
- sd(d_k) on M is 0.009–0.044. M_k is 4–9× sd (heavy tails: bike 8.8×, wind 4.9×, diamonds 8×). That is why the range constant is so loose.
- t_b, range → EB:
  - bike .107 → .017
  - wind .174 → .016
  - diamonds .059 → .0016
  - moneyball .44–.57 → .049–.061
- **m_needed for population deployment on bike: 1.3·10⁵ (E3) and 1.7·10⁵ (E3b), against m = 1296.** That is ≈ 100× more
  unlabeled target rows. Elsewhere it is infinite: no positive batch margin.

## What this means
1. **The population claim is unlabeled-data-limited, not label-limited.** With EB constants the population term scales as
   sd·sqrt(log/m). Given ~10⁵ unlabeled target covariates, VECTOR's population mode would deploy on bike. Unlabeled
   covariates are cheap in many deployments, so the next protocol should decouple U (large, unlabeled) from the labeled V.
   The current benchmark splits cap U at about 1300.
2. **The structural feature map matters more than the noise geometry.**
   - F-quantile bins (piecewise-constant residual shift) double the realised gain over [1, d].
   - The union geometry gives nothing over coord on real data.
3. **The T5-EB lemma is a clean, reusable improvement.**
   - Valid in 16 000 draws.
   - Covariate-only, so it fits the feature-only W rule.
   - Strictly tighter than T5 whenever sd(d) ≪ M_k.
4. **Validity holds throughout:** 0 harmful deployments in 600 arm-units of W5.

## Not shown by W5
- No new dataset: everything is second use of the dev tasks.
- No confirmation.
- The bins φ was not validated on the known-law semi-synthetic family (its validity is DECLARED_SENSITIVITY like every
  real-data arm).
