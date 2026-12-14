"""A4-ADAPTIVE-SEARCH S1 (protocol.md). python sim_a4.py {s0,s1}"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E, groupsim as GS

BETA = np.r_[np.full(3, np.sqrt(1.0 / 3)), np.zeros(GS.P - 3)]
G = 60


def family(cell, K, C, XS, yS, rng):
    lams = {1: [1.0], 3: [100., 10., 1.], 5: [1000., 100., 10., 1., .1]}[C]
    epss = {1: [.2], 3: [.05, .1, .2], 5: [.025, .05, .1, .15, .2]}[C]
    mu = yS.mean(); fams = []
    W = rng.normal(0, np.sqrt(.1), (K, GS.P))
    subs = [rng.choice(GS.P, 3, replace=False) for _ in range(K)]
    if cell == "POS": subs[0] = np.array([0, 1, 2])
    for k in range(K):
        if cell in ("N1", "POS"):
            fams.append([GS.ridge(XS, yS, l, cols=subs[k]) for l in lams])
        else:
            w = W[0] if cell == "N3" else W[k]
            fams.append([(lambda Q, e=e, w=w: mu + e * np.tanh(Q @ w)) for e in epss])
    return fams


def one(cell, K, C, seed):
    rng = np.random.default_rng(seed)
    beta = BETA if cell == "POS" else None
    XS, yS, gS = GS.draw(G, "bal", rng, beta); XV, yV, gV = GS.draw(G, "bal", rng, beta)
    XF, yF, gF = GS.draw(2000, "bal", rng, beta)
    fams = family(cell, K, C, XS, yS, rng); L = 2 * np.var(yS); anc = GS.anchor(yS)
    order = rng.permutation(G)
    aV, aF = anc(XV), anc(XF)
    Z = np.array([[GS.group_Z(aV, m(XV), yV, gV, L)[order] for m in fam] for fam in fams])       # K, C, G
    tg = np.array([[GS.group_Z(aF, m(XF), yF, gF, L).mean() for m in fam] for fam in fams])     # K, C
    Sloss = np.array([np.mean(np.minimum((yS - fam[-1](XS)) ** 2, L)) for fam in fams])
    flatZ, flattg = Z.reshape(K * C, G), tg.reshape(-1)
    lw = E.log_wealth_grid(flatZ)
    out = {}
    j = int(np.argmax(flatZ.sum(1)))                                     # (i) lowest V loss = largest total gain
    out["naive"] = (bool(lw[j].max() >= np.log(20)), flattg[j])
    k = int(np.argmin(Sloss)); thr = np.log(C / .05)                     # (ii)
    cert = [c for c in range(C) if lw[k * C + c].max() >= thr]
    out["sonly"] = (bool(cert), tg[k, max(cert, key=lambda c: lw[k * C + c][-1])] if cert else np.nan)
    thr = np.log(K * C / .05); cert = [i for i in range(K * C) if lw[i].max() >= thr]          # (iii)
    out["bonf"] = (bool(cert), flattg[max(cert, key=lambda i: lw[i][-1])] if cert else np.nan)
    cum = np.concatenate([np.zeros((K * C, 1)), np.cumsum(flatZ, 1)[:, :-1]], 1)               # (iv) past only
    pick = np.argmax(cum, 0)                                             # ties -> first model
    zp = flatZ[pick, np.arange(G)]
    rj = bool(E.grid(zp[None])[0][0]); fin = int(np.argmax(flatZ.sum(1)))
    out["preq"] = (rj, flattg[fin]); out["preq_policy_tg"] = float(np.mean(flattg[pick]))
    return out


def _one(a): return one(*a)


def main(phase):
    from multiprocessing import get_context
    s2 = phase == "s2"
    if s2:
        cells = [(c, K, C) for c in ("N2", "N3", "POS") for K in (5, 20) for C in (3, 5)]
    else:
        cells = [(c, K, C) for c in ("N1", "N2", "POS") for K in (1, 5) for C in (1, 3)] + [("N3", 5, C) for C in (1, 3)]
    f = open(HERE / f"raw/{phase}.jsonl", "w"); P = get_context("fork").Pool(4)
    for ci, (cell, K, C) in enumerate(cells):
        reps = (500 if cell == "POS" else 2000) if s2 else (20 if phase == "s0" else 300)
        off = 10_000 if phase == "s0" else (700_000 if s2 else 0)
        outs = P.map(_one, [(cell, K, C, 5_000_000 * (ci + 1) + r + off) for r in range(reps)], chunksize=20)
        row = dict(cell=cell, K=K, C=C, R=reps)
        for a in ("naive", "sonly", "bonf", "preq"):
            prom = np.array([o[a][0] for o in outs]); tg = np.array([o[a][1] for o in outs], float)
            row[a + "_promote"] = int(prom.sum()); row[a + "_false"] = int((prom & ~(tg > 0)).sum())
            row[a + "_true"] = int((prom & (tg > 0)).sum())
        row["preq_policy_tg_mean"] = float(np.mean([o["preq_policy_tg"] for o in outs]))
        f.write(json.dumps(row) + "\n"); f.flush(); print(row, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
