# D04-C report — fresh confirmation of the multi-index learner (Wave 3)
Protocol locked 00a08e8 before any run. Synthetic part: Kaggle e09 `ecg-d04c` (RTX kernel, CPU, 1 thread/worker),
640/640 units, 0 implementation failures. A duplicate copy was pushed to e08 for queue racing and is not used. Tables:
`D04C_TABLES.md`; verdict: `verdict.json`. Real part (descriptive) appended below when it finishes.

1. **Claim tested.** The frozen M1-ms (5 restarts; rank chosen by inner validation, not given) predicts better than
   every non-oracle baseline and recovers the latent subspace on fresh low-dimensional mechanisms (n ≥ 4,096, d ≤ 200).
2. **Verdict: CONFIRMED** (registered rule: ≥ 6/8 cells and every generator ≥ 1). 6/8 cells pass, with Bonferroni over
   the 8 cells, 10 seeds per cell and 0 failures.
3. **Passing cells.** H01 at both n (vs RFM: Δ MSE +0.160 / +0.060); H02 at both n (vs MLP-OPG: +0.033 / +0.008); H03 at
   n = 8,192 (vs RFM +0.064, capture 0.963); H04 at n = 8,192 (vs MLP-OPG +0.00049, lower bound +0.00007).
4. **Failing cells.**
   - H03 at n = 4,096: lowest risk (0.113 vs RFM 0.247), but mean capture is 0.664 < 0.9. With non-Gaussian
     (uniform) inputs, the second direction is not recovered in every seed at 4,096.
   - H04 at n = 4,096: single index with correlated inputs. M1-ms is lowest (0.0944), but MLP-OPG (0.0952) and SIR
     (0.0974) are within noise (Bonferroni lower bound −0.0003). This was predicted from the smoke unit and recorded
     before the results (HANDOFF_RV1 §6b).
5. **Size of the advantage.** It is large where the mechanism has ≥ 2 interacting/nonlinear directions (H01, H02, H03):
   classical SIR/SAVE fail (capture 0.11–0.62), and RFM recovers H01 but with 1.6–2.6× the risk. It is negligible for a
   monotone single index (H04), where SIR/MLP-OPG already work.
6. **Risk vs oracle.** At n = 8,192, M1-ms is within 0.5–7 % of the oracle-B head on all four mechanisms.
7. **Boundary (from D04-S/D04-D, not re-tested).** n ≤ 2,048, d = 500, and real heavy-tailed data (santander
   divergence) remain outside the claim.
8. **Multiplicity / selection.** One frozen method, one gate, Bonferroni over cells; no method selection after the
   start. The seeds and mechanisms are new.
9. **Platform / replication.** All synthetic arms ran in one kernel. The duplicate e08 run (same code and seeds, a
   different Kaggle RTX kernel) finished later; all 640/640 units are bit-identical in risk and capture (max relative
   difference 0). D04 learners (torch CPU, 1 thread) are reproducible across Kaggle kernels.
10. **No SOTA/novelty claim.** The method family is known (learned linear projection + nonlinear head; relatives MAVE,
    OPG, RFM). The confirmed statement is narrow: on smooth multi-index mechanisms with n ≥ 4,096 and d ≤ 200, this
    implementation beats the tested baselines in risk and recovers B.
11. **Real data:** see below (descriptive only).
12. **Artifacts.** `raw/synth.jsonl`, `raw/smoke.jsonl` (Kaggle), `raw/smoke_local.jsonl`, `raw/pip_freeze.txt`,
    `analyse_d04c.py`.

## Real data (descriptive, confirmation partition; local 4 vCPU, all arms on one machine; 36/36 units, 0 failures)
Mean RMSE over the 3 registered reps (n_train ≤ 10,000):
| task | M1-ms | LightGBM | MLP | RFM |
|---|---|---|---|---|
| avocado_sales (d = 14) | 0.328 | **0.269** | 0.306 | 0.294 |
| beijing_pm25 (d = 14) | 82.9 | **74.0** | 80.4 | 75.9 |
| mip2016_runtime (d = 149, n = 870) | 4.0e10 (diverges) | **2.57e4** | 2.0e9 (diverges) | 2.91e4 |

As expected from D04-S, there is no real-task advantage. M1-ms is the worst arm on every task. On mip2016_runtime (heavy-
tailed runtimes, small n) it diverges like the santander case in D04-S, and so does the MLP. These results are outside
the confirmed claim and do not change the verdict. They reinforce the condition for any real-data use: an input/target
robustness mechanism (clipping or robust loss) would have to be registered and tested separately. M1-ms takes 430–515 s
per fit at n = 10,000, d = 14 (5 restarts) vs seconds for LightGBM.
