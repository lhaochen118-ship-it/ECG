# B2-STRONG-SDR-BASELINES — protocol (S1, locked before run)

Question: does the M1 successor (R0 and the B1 variants) have a measurable advantage over strong SDR baselines on
the same cells after compute matching? Prediction and subspace recovery are reported separately.
Cells: exactly the B1 S1 cells (B1-ROBUST-SMOKE/bdata.py; 4 regimes x n {512,1024} x d {20,50} x seeds {0,1,2}),
same data seeds, same test sets, no feature preprocessing beyond each method's own documented standardisation.
Arms (research_v2/lib/sdr.py, written 13-12 with its own tests; research_v1 D04 code): MAVE (Xia et al. 2002,
full-space kernel weights, OPG start), RMAVE (refined weights), SMAVE (Wang & Yin 2008, lasso B-update, BIC-type
lambda on training data only), MLP-OPG (D04-D), each with the D04-D MLP head on the estimated 2-dim projection
(head_on); LGB (D04-S LightGBM, early stopping on the inner split). Rank r = 2 given to the SDR methods (oracle
rank; M1 chooses its rank from {1, 2, 4} — reported as a difference in favour of the baselines).
Tuning budget: zero for every arm (all defaults fixed above); compute reported as fit seconds (1 CPU thread).
Deferred (blueprint: only if a D04 variant stays promising): RFM, ordinary MLP, neural multi-index (ICLR 2026),
spectral/Hermite (NeurIPS 2025).
Metrics: test MSE (primary), MAE, Huber; capture; fit time; divergence.
Gate (PASS): in at least one non-trivial regime (t3, contam or corr) the best B1 arm (R0 or a variant that passed
B1) has a lower geometric-mean MSE than the best B2 baseline of that regime with the paired 95% t-interval of the
log-ratio over the 12 cells excluding 0, AND its fit time is reported (cost-adjusted: if it is > 20x slower than
that baseline, the result is labelled "not efficient"). FAIL: only parity or worse -> contribution is at most a
benchmark/diagnostic, B3/B4 pruned.
