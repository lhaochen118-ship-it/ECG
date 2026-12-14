"""A1-DUAL-REFERENCE S0/S1 (protocol.md). python sim_a1.py {s0,s1}"""
import itertools, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E, groupsim as GS

BETA = np.r_[np.full(3, np.sqrt(1.0 / 3)), np.zeros(GS.P - 3)]


def models(sc, XS, yS):
    n = len(yS); anc = GS.anchor(yS)
    if sc == "S1": inc, cand = GS.knn(XS, yS, 1), GS.ridge(XS, yS, 10 * n)
    elif sc == "S2": inc, cand = GS.ridge(XS, yS, 10 * n), GS.ridge(XS, yS, 1e-3)
    else: inc, cand = GS.ridge(XS, yS, 1.0, cols=[0]), GS.ridge(XS, yS, 1.0)
    return inc, cand, anc


def one(sc, G, kind, seed, nf=2000):
    rng = np.random.default_rng(seed)
    beta = None if sc in ("S1", "S2") else BETA
    XS, yS, gS = GS.draw(G, kind, rng, beta)
    XV, yV, gV = GS.draw(G, kind, rng, beta, -1.0 if sc == "S4" else 1.0)
    XF, yF, gF = GS.draw(nf, kind, rng, beta, -1.0 if sc == "S4" else 1.0)
    inc, cand, anc = models(sc, XS, yS)
    L = 2 * np.var(yS)
    pV = dict(i=inc(XV), c=cand(XV), a=anc(XV)); pF = dict(i=inc(XF), c=cand(XF), a=anc(XF))
    tg_i = GS.group_Z(pF["i"], pF["c"], yF, gF, L).mean() * L
    tg_a = GS.group_Z(pF["a"], pF["c"], yF, gF, L).mean() * L
    order = rng.permutation(G)
    Zi = GS.group_Z(pV["i"], pV["c"], yV, gV, L)[order]; Za = GS.group_Z(pV["a"], pV["c"], yV, gV, L)[order]
    Zd = GS.group_Z(.5 * (pV["i"] + pV["a"]), pV["c"], yV, gV, L)[order]
    ro = rng.permutation(len(yV))
    Ri = GS.row_Z(pV["i"], pV["c"], yV, L)[ro]; Ra = GS.row_Z(pV["a"], pV["c"], yV, L)[ro]
    return dict(tg_i=tg_i, tg_a=tg_a, Zi=Zi, Za=Za, Zd=Zd, Ri=Ri, Ra=Ra)


def _one(a): return one(*a)


def main(phase):
    from multiprocessing import get_context
    s2 = phase == "s2"
    reps0 = 20 if phase == "s0" else 300
    f = open(HERE / f"raw/{phase}.jsonl", "w")
    grid = itertools.product(["S1", "S2", "S3", "S4"], [60, 100, 200] if s2 else [30, 60], ["bal", "1to10", "1to50"] if s2 else ["bal", "1to10"])
    P = get_context("fork").Pool(4)
    for ci, (sc, G, kind) in enumerate(grid):
        reps = (2000 if sc in ("S1", "S2") else 500) if s2 else reps0
        off = 10_000 if phase == "s0" else (900_000 if s2 else 0)
        outs = P.map(_one, [(sc, G, kind, 4_000_000 * (ci + 1) + r + off, 500 if s2 else 2000) for r in range(reps)], chunksize=20)
        st = lambda k: np.stack([o[k] for o in outs])
        tg_i, tg_a = st("tg_i"), st("tg_a")
        SR, sSR = E.grid(st("Zi")); FS, sFS = E.grid(st("Za")); D, _ = E.grid(st("Zd"))
        n = min(len(o["Ri"]) for o in outs)
        RSR, _ = E.grid(np.stack([o["Ri"][:n] for o in outs])); RFS, _ = E.grid(np.stack([o["Ra"][:n] for o in outs]))
        tp_i, tp_a = tg_i > 0, tg_a > 0
        row = dict(scenario=sc, G=G, sizes=kind, R=reps, mean_tg_inc=float(tg_i.mean()), mean_tg_anc=float(tg_a.mean()),
                   frac_tg_inc_pos=float(tp_i.mean()), frac_tg_anc_pos=float(tp_a.mean()),
                   A_promote=int(SR.sum()), A_falseSR=int((SR & ~tp_i).sum()), A_misread=int((SR & ~tp_a).sum()),
                   B_SR=int(SR.sum()), B_FS=int(FS.sum()), B_promote=int((SR & FS).sum()),
                   B_falseSR=int((SR & ~tp_i).sum()), B_falseFS=int((FS & ~tp_a).sum()),
                   B_falsePromote=int((SR & FS & ~(tp_i & tp_a)).sum()),
                   C_FS=int(FS.sum()), C_falseFS=int((FS & ~tp_a).sum()),
                   D_promote=int(D.sum()), D_false_vs_inc=int((D & ~tp_i).sum()), D_false_vs_anc=int((D & ~tp_a).sum()),
                   E_SR=int(RSR.sum()), E_FS=int(RFS.sum()), E_falseSR=int((RSR & ~tp_i).sum()), E_falseFS=int((RFS & ~tp_a).sum()),
                   med_stop_SR=float(np.median(sSR)), med_stop_FS=float(np.median(sFS)),
                   xnull=sc in ("S1", "S2"), A_promote_xnull=int(SR.sum()) if sc in ("S1", "S2") else None,
                   B_FS_xnull=int(FS.sum()) if sc in ("S1", "S2") else None)
        f.write(json.dumps(row) + "\n"); f.flush(); print(sc, G, kind, {k: row[k] for k in ("mean_tg_inc", "mean_tg_anc", "A_promote", "B_FS", "C_falseFS")}, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
