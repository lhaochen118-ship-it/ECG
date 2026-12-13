"""A3-POWER S1 (protocol.md). python sim_a3.py s1 -> raw/s1.jsonl"""
import itertools, json, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E

S, HOR = .25, 400


def sizes(kind, G, rng):
    if kind == "bal": return np.full(G, 20)
    m = np.r_[np.full(G // 2, 2), np.full(G - G // 2, 100)]; rng.shuffle(m); return m


def group_Z(R, G, delta, kind, icc, rng):
    Z = np.empty((R, G))
    for r in range(R):
        m = sizes(kind, G, rng); b = rng.normal(0, np.sqrt(icc), G)
        z = np.clip(S * (delta + np.repeat(b, m) + rng.normal(0, np.sqrt(1 - icc), m.sum())), -1, 1)
        Z[r] = np.add.reduceat(z, np.r_[0, np.cumsum(m)[:-1]]) / m
    return Z


def main():
    out = HERE / "raw/s1.jsonl"; f = open(out, "w")
    cells = list(itertools.product([0, .2, .5], ["bal", "1to50"], [0, .6]))
    for ci, (delta, kind, icc) in enumerate(cells):
        R = 300 if delta == 0 else 200
        rng = np.random.default_rng(1_000_000 * (ci + 1))
        Zh = group_Z(R, HOR, delta, kind, icc, rng)                # one horizon stream per rep
        for name, fn in E.METHODS.items():
            t0 = time.time()
            if name == "seqfix":
                res = {G: fn(Zh[:, :G])[0] for G in (50, 100)}
                rej = {G: int(res[G].sum()) for G in res}; n80 = None; med = None
            else:
                rj, st = fn(Zh)
                rej = {G: int((st <= G).sum()) for G in (50, 100)}
                n80 = float(np.quantile(st, .8)) if (st <= HOR).mean() >= .8 else None
                med = float(np.median(st))
            row = dict(delta=delta, sizes=kind, icc=icc, method=name, R=R, rej50=rej[50], rej100=rej[100], n80=n80,
                       median_stop=med, secs=round(time.time() - t0, 3))
            if name == "ebcs":
                L = E.ebcs_lower(Zh[:, :100]); row["ebcs_lower100_mean"] = float(((L.max(1)) * 2 - 1).mean())
            f.write(json.dumps(row) + "\n"); f.flush()
        print(ci, delta, kind, icc, flush=True)


if __name__ == "__main__":
    main()
