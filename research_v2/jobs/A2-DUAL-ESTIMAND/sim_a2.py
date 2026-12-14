"""A2-DUAL-ESTIMAND S1 (protocol.md). python sim_a2.py -> raw/s1.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E

CG = np.linspace(-.4, .4, 81)


def size_law(design):
    if design == "S1": k = np.array([10]); p = np.array([1.]); nmax = 10
    elif design in ("S2", "S5"): k = np.array([5, 100]); p = np.array([.5, .5]); nmax = 100
    elif design == "S3":
        rng = np.random.default_rng(7); s = np.clip(np.round(np.exp(rng.normal(np.log(10), 1, 2_000_000))), 2, 200)
        k, c = np.unique(s, return_counts=True); p = c / c.sum(); nmax = 200
    else:
        k = np.arange(2, 101); p = k ** -1.5; p = p / p.sum(); nmax = 100
    return k.astype(int), p, nmax


def mu_fn(design, cell, k, p):
    if cell == "reversal": return np.where(k == 5, .40, -.05)
    if cell == "alt": return np.full(len(k), .05)
    if design == "S1": return np.zeros(len(k))
    h = np.log(k); h = (h - (p * h).sum()) / np.sqrt((p * (h - (p * h).sum()) ** 2).sum())
    b = .1 if cell == "nullC" else -.1
    a = -b * (p * h).sum() if cell == "nullC" else -b * (p * k * h).sum() / (p * k).sum()
    return a + b * h


def cells():
    out = [("S1", "null"), ("S1", "alt"), ("S2", "reversal")]
    for d in ("S2", "S3", "S4"): out += [(d, "nullC"), (d, "nullP"), (d, "alt")]
    return out + [("S5", "reversal"), ("S5", "nullP")]


def cs_bounds(D, scale, alpha=.05):
    """two-sided CS at the final time by inverting one-sided tests over CG. D: (R, G) increments per unit
    (already the per-unit statistic, e.g. mean d or sum d / N_max), scale: function c -> divisor."""
    R = D.shape[0]; lo = np.full(R, -np.inf); hi = np.full(R, np.inf)
    for c in CG:
        rej_le, _ = E.grid((D - c) / scale(c), alpha / 2)        # H0: mean <= c
        rej_ge, _ = E.grid((c - D) / scale(c), alpha / 2)        # H0: mean >= c
        lo = np.where(rej_le, np.maximum(lo, c), lo); hi = np.where(rej_ge, np.minimum(hi, c), hi)
    return lo, hi


def main(phase="s1"):
    s2 = phase == "s2"
    f = open(HERE / f"raw/{phase}.jsonl", "w")
    for ci, (design, cell) in enumerate(cells()):
        k, p, nmax = size_law(design); mu = mu_fn(design, cell, k, p)
        dC = float((p * mu).sum()); dP = float((p * k * mu).sum() / (p * k).sum())
        assert np.abs(mu).max() <= .45 + 1e-9, (design, cell, np.abs(mu).max())
        cap = 50 if design == "S5" else nmax
        for G in ((100, 200) if s2 else (50, 100)):
            rng = np.random.default_rng(2_000_000 * (ci + 1) + G + (555 if s2 else 0))
            R = (2000 if cell.startswith("null") else 500) if s2 else 300; res = {m: [] for m in ("C_le", "C_ge", "P_le", "P_ge", "row_le", "row_ge", "bootC_pos", "bootP_pos",
                                             "clip_le", "clip_ge", "halt_le", "halt_ge", "trunc_le", "trunc_ge")}
            DC = np.empty((R, G)); DPs = np.empty((R, G)); Ns = np.empty((R, G), int); rows = []
            for r in range(R):
                N = rng.choice(k, G, p=p); m = np.repeat(mu[np.searchsorted(k, N)], N)
                d = m + np.repeat(rng.uniform(-.2, .2, G), N) + rng.uniform(-.3, .3, N.sum())
                st = np.r_[0, np.cumsum(N)[:-1]]
                S = np.add.reduceat(d, st); DC[r] = S / N; DPs[r] = S; Ns[r] = N
                rows.append(rng.permutation(d)[:4000])
            for sgn, tag in ((1, "le"), (-1, "ge")):
                res["C_" + tag] = E.grid(sgn * DC)[0]
                res["P_" + tag] = E.grid(sgn * DPs / nmax)[0]
                rw = np.full((R, 4000), 0.0); L = [len(x) for x in rows]
                for r in range(R): rw[r, :L[r]] = sgn * rows[r]
                res["row_" + tag] = E.grid(rw)[0]
                if design == "S5":
                    res["clip_" + tag] = E.grid(np.clip(sgn * DPs / cap, -1, 1))[0]
                    ok = Ns <= cap; first_bad = np.where(ok.all(1), G, (~ok).argmax(1))
                    rj, stp = E.grid(np.clip(sgn * DPs / cap, -1, 1)); res["halt_" + tag] = rj & (stp <= first_bad)
                    res["trunc_" + tag] = E.grid(np.where(ok, sgn * DPs / cap, 0.0))[0]
            bC, bP = [], []
            for r in range(R):
                idx = rng.integers(0, G, (1000, G))
                bC.append(np.quantile(DC[r][idx].mean(1), .05) > 0)
                bP.append(np.quantile(DPs[r][idx].sum(1) / Ns[r][idx].sum(1), .05) > 0)
            res["bootC_pos"], res["bootP_pos"] = np.array(bC), np.array(bP)
            loC, hiC = cs_bounds(DC, lambda c: 1 + abs(c))
            # participant CS: H0 Delta_P <= c  <=>  E[S - c N] <= 0, increment scale N_max (1+|c|)
            lo = np.full(R, -np.inf); hi = np.full(R, np.inf)
            for c in CG:
                a_ = E.grid((DPs - c * Ns) / (nmax * (1 + abs(c))), .025)[0]; b_ = E.grid((c * Ns - DPs) / (nmax * (1 + abs(c))), .025)[0]
                lo = np.where(a_, np.maximum(lo, c), lo); hi = np.where(b_, np.minimum(hi, c), hi)
            row = dict(design=design, cell=cell, G=G, R=R, nmax=nmax, cap=cap, dC=dC, dP=dP,
                       rej={m: int(np.sum(v)) for m, v in res.items() if len(v)},
                       csC=dict(cover=int(((loC <= dC) & (hiC >= dC)).sum()), width=float(np.median(np.minimum(hiC, .4) - np.maximum(loC, -.4))),
                                pos=int((loC > 0).sum()), neg=int((hiC < 0).sum())),
                       csP=dict(cover=int(((lo <= dP) & (hi >= dP)).sum()), width=float(np.median(np.minimum(hi, .4) - np.maximum(lo, -.4))),
                                pos=int((lo > 0).sum()), neg=int((hi < 0).sum())),
                       capped_frac=float((Ns > cap).mean()))
            f.write(json.dumps(row) + "\n"); f.flush(); print(design, cell, G, row["rej"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "s1")
