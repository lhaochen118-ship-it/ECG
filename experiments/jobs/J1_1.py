"""J1.1 — validity of the shared e-process (Lemma 1 / Theorem 1). Gate G0.

6 null generators with E[Z]=0, Z>=-1 (4 of tests/test_evalue.py + skewed Beta + 3-point discrete) and one
alternative (mean 0.05, sd 0.3). reps=2000, horizon=1000, alpha=0.05 (registry config). Vectorised.
"""
import numpy as np

from bench.stats import rate_ok
from ecl.evalue import DEFAULT_GRID, log_threshold

ALPHA, REPS, HORIZON = 0.05, 2000, 1000
NULLS = {
    "rademacher": lambda r, s: r.choice([-1.0, 1.0], size=s),
    "skewed": lambda r, s: np.where(r.random(s) < 0.1, -1.0, 1.0 / 9.0),
    "small_var": lambda r, s: np.clip(r.normal(0.0, 0.05, size=s), -1, None),
    "heavy_upper": lambda r, s: np.where(r.random(s) < 0.5, -0.5, r.exponential(0.5, size=s)),
    "beta_skew": lambda r, s: 5.0 * r.beta(0.5, 2.0, size=s) - 1.0,           # mean 0, support [-1, 4]
    "discrete3": lambda r, s: r.choice([-1.0, 0.0, 2.0], p=[0.4, 0.4, 0.2], size=s),
}
ALT = {"alt_mean005": lambda r, s: np.clip(r.normal(0.05, 0.3, size=s), -1, None)}


def units(cfg):
    return [dict(uid=f"{k}", gen=k, seed=i, est_s=20.0) for i, k in enumerate(list(NULLS) + list(ALT))]


def run(u):
    rng = np.random.default_rng(1100 + u["seed"])
    gen = {**NULLS, **ALT}[u["gen"]]
    crossed_any = np.zeros(REPS, bool)
    first = np.full(REPS, -1)
    for lo in range(0, REPS, 250):                      # chunks keep memory at ~40 MB
        z = gen(rng, (min(250, REPS - lo), HORIZON))
        assert z.min() >= -1 - 1e-12
        logw = np.cumsum(np.log1p(z[:, :, None] * DEFAULT_GRID[None, None, :]), axis=1)
        m = logw.max(axis=2, keepdims=True)
        mix = (m + np.log(np.mean(np.exp(logw - m), axis=2, keepdims=True)))[..., 0]
        cr = mix >= log_threshold(ALPHA)
        crossed_any[lo:lo + len(z)] = cr.any(1)
        first[lo:lo + len(z)] = np.where(cr.any(1), cr.argmax(1) + 1, -1)
    k = int(crossed_any.sum())
    return [dict(gen=u["gen"], null=u["gen"] in NULLS, rejections=k, reps=REPS, rate=k / REPS,
                 median_stopping_time=float(np.median(first[first > 0])) if k else None)]


def reduce(rows, cfg):
    nulls = [r for r in rows if r["null"]]
    alts = [r for r in rows if not r["null"]]
    checks = {r["gen"]: rate_ok(r["rejections"], r["reps"], ALPHA) for r in nulls}
    power = {r["gen"]: r["rate"] for r in alts}
    ok = len(nulls) == len(NULLS) and all(c["ok"] for c in checks.values()) and all(p >= 0.9 for p in power.values())
    return dict(gate="G0", result="PASS" if ok else "FAIL", null_checks=checks, power=power,
                rule="every null rate <= alpha + 3 SE; power >= 0.9")
