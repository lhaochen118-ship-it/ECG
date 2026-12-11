"""Statistics used by every job (plan §21 'Giao thức chung', lessons HMM-M L15/L16/L20).

* rate_ok: validity rule  rate <= alpha + 3 SE  with SE = sqrt(alpha (1 - alpha) / reps)
* boot_ci: percentile bootstrap CI of a mean (paired differences across splits)
* wilcoxon_holm: paired Wilcoxon signed-rank across datasets, Holm-corrected
* wtl: win/tie/loss by CI ("significantly worse" = CI of the difference entirely above 0)
"""
from __future__ import annotations

import numpy as np


def se_rate(alpha, reps):
    return float(np.sqrt(alpha * (1 - alpha) / reps))


def rate_ok(k, reps, alpha=0.05):
    rate = k / reps
    thr = alpha + 3 * se_rate(alpha, reps)
    return dict(rate=rate, k=int(k), reps=int(reps), threshold=thr, ok=bool(rate <= thr))


def boot_ci(x, B=10_000, level=0.95, seed=0):
    x = np.asarray(x, float)
    if len(x) == 0:
        return (np.nan, np.nan, np.nan)
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), size=(B, len(x)))].mean(1)
    lo, hi = np.quantile(m, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(x.mean()), float(lo), float(hi)


def wtl(diffs_by_dataset, B=10_000):
    """diffs = method - reference (lower loss is better). Returns per-dataset verdicts and counts."""
    out, cnt = {}, dict(win=0, tie=0, loss=0)
    for k, d in diffs_by_dataset.items():
        m, lo, hi = boot_ci(d, B)
        v = "loss" if lo > 0 else "win" if hi < 0 else "tie"
        out[k] = dict(mean=m, lo=lo, hi=hi, verdict=v)
        cnt[v] += 1
    return out, cnt


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (len(p) - r) * p[i])
        adj[i] = min(1.0, run)
    return adj


def wilcoxon_holm(pairs):
    """pairs: {name: (a_values, b_values)} -> Holm-adjusted two-sided Wilcoxon p per name."""
    from scipy.stats import wilcoxon
    names, ps = [], []
    for k, (a, b) in pairs.items():
        d = np.asarray(a) - np.asarray(b)
        ps.append(1.0 if np.allclose(d, 0) else float(wilcoxon(d).pvalue))
        names.append(k)
    return dict(zip(names, holm(ps)))


def loglog_slope(ns, errs):
    ns, errs = np.log(np.asarray(ns, float)), np.log(np.asarray(errs, float))
    return float(np.polyfit(ns, errs, 1)[0])
