"""A1-PARTICIPANT-CS simulation (THEORY.md P1–P4). Vectorised over reps. L = 1, d_gi ∈ {−1, +1}.
python sim_a1.py {s0,s1,s2,s3} [--out FILE]   (s2/s3 read the method shortlist from protocol, see PHASES)"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v2.lib import eproc as E  # noqa: E402

ALPHA, L = .05, 1.0
CGRID = np.round(np.arange(-1.0, 1.0001, .01), 4)   # dP in [-L, L]


# ---------------------------------------------------------------- group-size laws (design constants)
def law(design):
    """returns (k support, pmf, nmax or None, sampler(rng, shape)) ; pmf truncated far in the tail for moments only."""
    if design == "balanced": k, p = np.array([10]), np.array([1.])
    elif design == "reversal": k, p = np.array([5, 100]), np.array([.5, .5])
    elif design == "lognormal":
        from scipy.stats import lognorm
        k = np.arange(1, 201); F = lognorm(1.0, scale=10.0).cdf; p = F(k + .5) - F(k - .5); p /= p.sum()
    elif design == "zipf": k = np.arange(1, 101); p = k ** -1.5; p /= p.sum()
    elif design == "geometric": k = np.arange(1, 4001); p = .1 * .9 ** (k - 1); p /= p.sum()
    elif design == "pareto":  # N = ceil(3 U^{-1/1.5}); P(N > j) = (3/j)^1.5 for j >= 3
        k = np.arange(3, 2_000_001); sf = lambda j: np.minimum(1.0, (3.0 / j) ** 1.5); p = sf(k - 1) - sf(k)
    else: raise ValueError(design)
    nmax = {"balanced": 10, "reversal": 100, "lognormal": 200, "zipf": 100}.get(design)
    if design == "geometric": samp = lambda rng, sh: rng.geometric(.1, sh)
    elif design == "pareto": samp = lambda rng, sh: np.ceil(3.0 * rng.random(sh) ** (-1 / 1.5)).astype(np.int64)
    else: samp = lambda rng, sh: rng.choice(k, sh, p=p)
    return k, p, nmax, samp


def moments(design):
    k, p, nmax, _ = law(design)
    m1 = float((k * p).sum()); m2 = float((k.astype(float) ** 2 * p).sum()) if design != "pareto" else np.inf
    med = int(k[np.searchsorted(np.cumsum(p), .5)])
    return k, p, nmax, m1, m2, med


def theta_fn(design, hyp):
    """theta(N) = 2 p(N) - 1 (mean row gain of a group of size N): two-type informative size. Returns (fn, dP, dC)."""
    k, p, nmax, m1, m2, med = moments(design)
    small = k <= med
    a, b = float((k * p * small).sum()), float((k * p * ~small).sum())
    if design == "balanced":
        ts = {"nullP": 0.0, "alt": .1, "equal": .1}[hyp]; tl = ts
    else:
        ts = .1 if hyp == "equal" else .3
        dP = {"nullP": 0.0, "alt": .1, "reversal": -.05, "equal": None}[hyp]
        tl = ts if hyp == "equal" else (dP * m1 - ts * a) / b
    assert abs(tl) <= 1 and abs(ts) <= 1, (design, hyp, tl)
    dP = (ts * a + tl * b) / m1
    dC = float(ts * p[small].sum() + tl * p[~small].sum())
    return (lambda N: np.where(N <= med, ts, tl)), dP, dC


def simulate(design, hyp, R, T, seed):
    _, _, _, samp = law(design); th, dP, dC = theta_fn(design, hyp)
    rng = np.random.default_rng(seed)
    N = samp(rng, (R, T)).astype(np.int64)
    S = 2.0 * rng.binomial(N, (1 + th(N)) / 2) - N
    return N.astype(float), S, dP, dC


# ---------------------------------------------------------------- methods: one-sided H0: dP <= c, return reject-by-t path (R, T)
def _cummax_cross(logw, thr): return np.maximum.accumulate(logw >= thr, axis=1)


def psi(x):
    return np.where(x >= 0, np.log1p(x + x * x / 2), -np.log1p(-x + x * x / 2))


def lam_seq(v, T, alpha):
    t = np.arange(1, T + 1)
    return np.sqrt(2 * np.log(1 / alpha) / (v * t * np.log1p(t)))


def m_pep_grid(N, S, c, nmax, alpha=ALPHA):
    Z = (S - c * N) / (nmax * (L + abs(c)))
    return _cummax_cross(E.log_wealth_grid(Z), np.log(1 / alpha))


def m_pep_agrapa(N, S, c, nmax, alpha=ALPHA):
    Z = E._check((S - c * N) / (nmax * (L + abs(c)))); mu, var = E._past_mean_var(Z)
    lam = np.clip(mu / (var + mu ** 2), 0, .9)
    return _cummax_cross(np.cumsum(np.log1p(lam * Z), 1), np.log(1 / alpha))


def m_ebcs(N, S, c, nmax, alpha=ALPHA):
    return np.maximum.accumulate(E.ebcs_lower((S - c * N) / (nmax * (L + abs(c))), alpha) > .5, axis=1)


def m_catoni(N, S, c, m2, alpha=ALPHA):
    v = m2 * (L + abs(c)) ** 2; lam = lam_seq(v, N.shape[1], alpha)[None]
    return _cummax_cross(np.cumsum(psi(lam * (S - c * N)) - lam ** 2 * v / 2, 1), np.log(1 / alpha))


def catoni_bounds(X, v, alpha, side):
    """Catoni CS bound path (R, T) for the mean of X with E[(X - mean)^2 | F] <= v: side='lower'/'upper', level alpha."""
    R, T = X.shape; lam = lam_seq(v, T, alpha); thr = np.log(1 / alpha) + v * np.cumsum(lam ** 2) / 2
    sg = 1.0 if side == "lower" else -1.0; Y = sg * X
    lo = np.full((R, T), Y.min() - 50 * np.sqrt(v)); hi = np.full((R, T), Y.max() + 50 * np.sqrt(v))
    tri = np.tril(np.ones((T, T)))                                   # tri[t, i] = 1 if i <= t
    for _ in range(45):                                              # f(m) = sum_{i<=t} psi(lam_i (Y_i - m)) decreasing in m
        mid = (lo + hi) / 2
        f = np.einsum("rti,ti->rt", psi(lam[None, None, :] * (Y[:, None, :] - mid[:, :, None])), tri)
        rej = f >= thr[None]                                         # mean(Y) <= mid rejected -> bound above mid
        lo, hi = np.where(rej, mid, lo), np.where(rej, hi, mid)
    b = (lo + hi) / 2
    return np.maximum.accumulate(b, 1) * sg if side == "lower" else np.minimum.accumulate(sg * b, 1) * 1.0


def ratio_bounds(N, S, m2, alpha):
    """P4: two-sided running ratio interval for dP at level alpha (alpha/4 per one-sided bound)."""
    a = alpha / 4
    sl, su = catoni_bounds(S, L * L * m2, a, "lower"), catoni_bounds(S, L * L * m2, a, "upper")
    nl, nu = np.maximum(catoni_bounds(N, m2, a, "lower"), 1.0), catoni_bounds(N, m2, a, "upper")
    lo = np.minimum(sl / nu, sl / nl); hi = np.maximum(su / nl, su / nu)
    return np.maximum.accumulate(np.clip(lo, -L, L), 1), np.minimum.accumulate(np.clip(hi, -L, L), 1)


def m_ratio_test(N, S, c, m2, alpha=ALPHA):
    a = alpha / 2
    sl = catoni_bounds(S, L * L * m2, a, "lower")
    nb = catoni_bounds(N, m2, a, "upper") if c >= 0 else np.maximum(catoni_bounds(N, m2, a, "lower"), 1.0)
    return np.maximum.accumulate(sl > c * nb, axis=1)


def m_cluster_agrapa(N, S, c, nmax, alpha=ALPHA):   # tests dC (other estimand)
    Z = (S / N - c) / (L + abs(c)); mu, var = E._past_mean_var(Z)
    lam = np.clip(mu / (var + mu ** 2), 0, .9)
    return _cummax_cross(np.cumsum(np.log1p(lam * Z), 1), np.log(1 / alpha))


def m_pep_wrongcap(N, S, c, nmax, alpha=ALPHA):     # negative control: cap 200 with clipping (estimand change)
    Z = np.clip((S - c * N) / (200 * (L + abs(c))), -1, 1); mu, var = E._past_mean_var(Z)
    lam = np.clip(mu / (var + mu ** 2), 0, .9)
    return _cummax_cross(np.cumsum(np.log1p(lam * Z), 1), np.log(1 / alpha))


CAP_METHODS = {"PEP_grid": m_pep_grid, "PEP_agrapa": m_pep_agrapa, "EBCS": m_ebcs}
M2_METHODS = {"CATONI_U": m_catoni, "RATIO_JOINT": m_ratio_test}


def run_cell(design, hyp, R, T, seed, methods, checkpoints, width=True):
    N, S, dP, dC = simulate(design, hyp, R, T, seed)
    k, p, nmax, m1, m2, med = moments(design)
    neg = design == "pareto"
    m2_use = float(((np.minimum(k, 200).astype(float)) ** 2 * p).sum()) if neg else m2
    row = dict(design=design, hyp=hyp, R=R, T=T, seed=seed, dP=dP, dC=dC, nmax=nmax, m1=m1, m2=m2_use, neg_control=neg,
               N_mean_obs=float(N.mean()), N_max_obs=float(N.max()), res={})
    for name in methods:
        if name in CAP_METHODS and nmax is None and not neg: continue          # cap methods need a known cap
        t0 = time.time()
        if name in CAP_METHODS:
            if neg: up = lambda c, a=ALPHA: m_pep_wrongcap(N, S, c, None, a); dn = lambda c, a=ALPHA: m_pep_wrongcap(N, -S, -c, None, a)
            else: up = lambda c, a=ALPHA, g=CAP_METHODS[name]: g(N, S, c, nmax, a); dn = lambda c, a=ALPHA, g=CAP_METHODS[name]: g(N, -S, -c, nmax, a)
        elif name in M2_METHODS:
            up = lambda c, a=ALPHA, g=M2_METHODS[name]: g(N, S, c, m2_use, a); dn = lambda c, a=ALPHA, g=M2_METHODS[name]: g(N, -S, -c, m2_use, a)
        elif name == "CLUSTER_agrapa":
            up = lambda c, a=ALPHA: m_cluster_agrapa(N, S, c, nmax, a); dn = lambda c, a=ALPHA: m_cluster_agrapa(N, -S, -c, nmax, a)
        r0 = up(0.0)                                  # one-sided test of H0: dP <= 0
        rneg = dn(0.0)                                # mirror test of H0: dP >= 0 (sign recovery)
        out = {f"rej0_G{G}": int(r0[:, G - 1].sum()) for G in checkpoints}
        out.update({f"rejneg_G{G}": int(rneg[:, G - 1].sum()) for G in checkpoints})
        stop = np.where(r0[:, -1], r0.argmax(1) + 1, T + 1); out["median_stop"] = float(np.median(stop))
        if width and name != "CLUSTER_agrapa":
            cov = ~(up(dP, ALPHA / 2) | dn(dP, ALPHA / 2))          # running two-sided CS covers dP up to t
            out.update({f"cover_G{G}": int(cov[:, G - 1].sum()) for G in checkpoints})
            if name == "RATIO_JOINT":
                lo, hi = ratio_bounds(N, S, m2_use, ALPHA)
                out.update({f"width_G{G}": float(np.mean(hi[:, G - 1] - lo[:, G - 1])) for G in checkpoints})
            else:
                inside = np.ones((R, len(checkpoints), len(CGRID)), bool)
                for j, c in enumerate(CGRID):
                    ex = up(c, ALPHA / 2) | dn(c, ALPHA / 2)
                    inside[:, :, j] = ~ex[:, [G - 1 for G in checkpoints]]
                w = inside.sum(2) * .01
                out.update({f"width_G{G}": float(w[:, i].mean()) for i, G in enumerate(checkpoints)})
        out["sec"] = round(time.time() - t0, 2); row["res"][name] = out
    return row


DESIGNS = ["balanced", "reversal", "lognormal", "zipf", "geometric", "pareto"]
HYPS = {"balanced": ["nullP", "alt"]}
METHODS_ALL = ["PEP_grid", "PEP_agrapa", "EBCS", "CATONI_U", "RATIO_JOINT", "CLUSTER_agrapa"]


def cells(phase):
    out = []
    for i, d in enumerate(DESIGNS):
        for j, h in enumerate(HYPS.get(d, ["nullP", "reversal", "alt", "equal"])):
            null = h in ("nullP", "reversal")
            out.append((d, h, (300 if null else 200) if phase == "s1" else 30, 100 if phase == "s1" else 40,
                        97_000_000 + 1000 * i + 10 * j + (phase == "s1")))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["s0", "s1"]); ap.add_argument("--out", default=None)
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args(); si, sk = map(int, a.shard.split("/"))
    out = Path(a.out or HERE / "raw" / f"{a.phase}.jsonl"); out.parent.mkdir(parents=True, exist_ok=True)
    done = {(json.loads(l)["design"], json.loads(l)["hyp"]) for l in open(out)} if out.exists() else set()
    cps = (50, 100) if a.phase == "s1" else (20, 40)
    with open(out, "a") as f:
        for d, h, R, T, seed in cells(a.phase)[si::sk]:
            if (d, h) in done: continue
            r = run_cell(d, h, R, T, seed, METHODS_ALL, cps); f.write(json.dumps(r) + "\n"); f.flush()
    print("RUN_DONE", out.name, flush=True)


if __name__ == "__main__":
    main()
