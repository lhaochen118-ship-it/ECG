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


def main(phase="s1"):
    out = HERE / f"raw/{phase}.jsonl"; f = open(out, "w")
    s2 = phase == "s2"; s3 = phase == "s3"
    cells = list(itertools.product([0, .1, .2] if s2 else [0, .2, .5], ["bal", "1to50"], [0, .6]))
    if s3: cells = [(0, "bal", .6), (0, "1to50", .6), (.2, "bal", .6), (.2, "1to50", .6)]
    GS = (100, 200) if (s2 or s3) else (50, 100)
    METH = {k: E.METHODS[k] for k in (("grid", "agrapa") if s3 else ("grid", "agrapa", "ons"))} if (s2 or s3) else E.METHODS
    for ci, (delta, kind, icc) in enumerate(cells):
        R = (2000 if delta == 0 else 500) if s2 else (10000 if delta == 0 else 2000) if s3 else (300 if delta == 0 else 200)
        rng = np.random.default_rng(1_000_000 * (ci + 1) + (777 if s2 else 333 if s3 else 0))
        Zh = group_Z(R, HOR, delta, kind, icc, rng)                # one horizon stream per rep
        for name, fn in METH.items():
            t0 = time.time()
            if name == "seqfix":
                res = {G: fn(Zh[:, :G])[0] for G in GS}
                rej = {G: int(res[G].sum()) for G in res}; n80 = None; med = None
            else:
                rj, st = fn(Zh)
                rej = {G: int((st <= G).sum()) for G in GS}
                n80 = float(np.quantile(st, .8)) if (st <= HOR).mean() >= .8 else None
                med = float(np.median(st))
            row = dict(delta=delta, sizes=kind, icc=icc, method=name, R=R, **{f"rej{G}": rej[G] for G in GS}, n80=n80,
                       median_stop=med, secs=round(time.time() - t0, 3))
            if name == "ebcs":
                L = E.ebcs_lower(Zh[:, :100]); row["ebcs_lower100_mean"] = float(((L.max(1)) * 2 - 1).mean())
            f.write(json.dumps(row) + "\n"); f.flush()
        print(ci, delta, kind, icc, flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "s1")
