"""Pre-registered analysis X2-SYNTH. Usage: python research_v7/results/X2-SYNTH/analysis.py <level>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import beta

from research_v7.common.analysis import by, load, write
from research_v7.common.core import cp_upper

D = Path(__file__).resolve().parent
A = 0.025
OUT = ("S1-05", "S1-06")


def cpu(k, n, conf):
    return 1.0 if k >= n else float(beta.ppf(conf, k + 1, n - k))


def isnull(did):
    return "null" in did or did.startswith("G_")


def main(level):
    rows = load(D, level)
    failed = [r.get("unit_id") for r in rows if r["status"] != "ok"]
    ok = [r for r in rows if r["status"] == "ok"]
    S = {}
    for (t, did), rs in sorted(by(ok, "test_id", "design_id").items()):
        reps = [x for r in rs for x in r["reps"]]
        n = len(reps)
        s = dict(test_id=t, n=n, Lw=rs[0]["Lw"])
        for tag in ("v6", "x"):
            s[tag] = dict(deploy=float(np.mean([x[f"{tag}_cert"] for x in reps])),
                          fc=int(sum(x[f"{tag}_false"] for x in reps)),
                          lcb_viol=int(sum(x[f"{tag}_lcb_viol"] for x in reps)),
                          harmful_sel=int(sum(x[f"{tag}_harmful_sel"] for x in reps)),
                          inactive_nonzero=int(sum(x[f"{tag}_inactive_nonzero"] for x in reps)),
                          mean_gain_dep=float(np.mean([x[f"{tag}_gain_dep"] for x in reps])),
                          rt_median=float(np.median([x[f"rt_{tag}"] for x in reps])))
        s["x_tr_cover"] = float(np.mean([x.get("x_tr_cover", True) for x in reps]))
        s["x_q_cover"] = float(np.mean([x.get("x_q_cover", True) for x in reps]))
        if "gstar_x" in reps[0]:
            s["gstar_x"] = dict(Counter(str(x["gstar_x"]) for x in reps))
        S[did] = s
    V = {}
    nulls = [d for d in S if isnull(d) and S[d]["test_id"] not in OUT]
    k = sum(S[d]["x"]["fc"] for d in nulls)
    n = sum(S[d]["n"] for d in nulls)
    G1 = dict(k=k, n=n, cp_upper95=cp_upper(k, n), pass_=cp_upper(k, n) <= A)
    inth = [d for d in S if S[d]["test_id"] not in OUT]
    conf = 1 - .05 / max(len(inth), 1)
    bad2 = {d: S[d]["x"]["fc"] for d in inth if cpu(S[d]["x"]["fc"], S[d]["n"], conf) > A + .01}
    G2 = dict(m=len(inth), conf=conf, failing=bad2, pass_=not bad2)
    G3 = {d: S[d]["x"]["deploy"] for d in ("tiltalt_Lw0.25", "tiltalt_Lw0.5") if d in S}
    G3 = dict(rates=G3, pass_=len(G3) == 2 and all(v >= .5 for v in G3.values()))
    bad4 = {d: (S[d]["v6"]["deploy"], S[d]["x"]["deploy"]) for d in S
            if S[d]["v6"]["deploy"] >= .8 and S[d]["x"]["deploy"] < S[d]["v6"]["deploy"] - .05}
    G4 = dict(failing=bad4, pass_=not bad4)
    inact = sum(S[d]["x"]["inactive_nonzero"] for d in S)
    G5 = dict(failed_units=failed, inactive_nonzero=inact, pass_=not failed and inact == 0 and len(S) == 46)
    S["_gate"] = dict(G1=G1, G2=G2, G3=G3, G4=G4, G5=G5)
    for t in sorted({S[d]["test_id"] for d in S if not d.startswith("_")}):
        ds = [d for d in S if not d.startswith("_") and S[d]["test_id"] == t]
        if t in OUT:
            V[t] = "REPORTED"
        else:
            okt = all(d not in bad2 and d not in bad4 for d in ds)
            if t == "S1-04":
                okt = okt and G3["pass_"]
            V[t] = "PASS" if okt else "FAIL"
    V["GATE_X2"] = "PASS" if all(g["pass_"] for g in (G1, G2, G3, G4, G5)) else "FAIL"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
