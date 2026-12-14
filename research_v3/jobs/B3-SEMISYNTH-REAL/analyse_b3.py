"""B3 analysis per protocol.md (locked before results). usage: python analyse_b3.py raw/b3_s1_*.jsonl
Interpretation fixed at lock: '0 divergences' = R2 has no divergent fit, TIMEOUT or IMPLEMENTATION_FAILURE in any of its
45 units; other arms' divergences are reported. Win interval = paired 95% t-interval of log(MSE_R2/MSE_base) over the 5 reps."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import stats
HERE = Path(__file__).resolve().parent
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
ok = [r for r in R if r.get("status") == "ROW"]; bad = [r for r in R if r.get("status") != "ROW"]
BASE = ["RMAVE", "SMAVE", "LGB", "LGB_HUBER"]; ARMS = ["R0", "R2"] + BASE
DATA = sorted({r["data"] for r in ok}); KEYS = [("clean", 0.0), ("yonly", .01), ("yonly", .05)]
def mse(d, sc, eta, arm):
    return {r["rep"]: r["mse"] for r in ok if (r["data"], r["scen"], r["eta"], r["arm"]) == (d, sc, eta, arm)}
gm = lambda v: float(np.exp(np.mean(np.log(v)))) if len(v) else float("nan")
def tci(l):
    l = np.asarray(l, float); m = l.mean(); h = stats.t.ppf(.975, len(l) - 1) * l.std(ddof=1) / np.sqrt(len(l)); return m, m - h, m + h
L = ["# B3-SEMISYNTH-REAL tables", "", f"rows {len(R)}; non-ROW {len(bad)}", "", "## Geo-mean clean-test MSE (5 reps)", "",
     "| data | contam | " + " | ".join(ARMS) + " |", "|---|---|" + "---|" * len(ARMS)]
for d in DATA:
    for sc, eta in KEYS:
        L.append(f"| {d} | {sc} {eta:g} | " + " | ".join(f"{gm(list(mse(d, sc, eta, a).values())):.4g}" for a in ARMS) + " |")
res, wins, clean = {}, 0, {}
for d in DATA:
    for sc, eta in KEYS:
        r2 = mse(d, sc, eta, "R2"); g = {b: gm(list(mse(d, sc, eta, b).values())) for b in BASE}
        best = min(g, key=g.get); bb = mse(d, sc, eta, best); reps = sorted(set(r2) & set(bb))
        lr = [np.log(r2[k] / bb[k]) for k in reps]; m, lo, hi = tci(lr) if len(lr) > 1 else (float("nan"),) * 3
        r0 = mse(d, sc, eta, "R0"); lr0 = [np.log(r2[k] / r0[k]) for k in sorted(set(r2) & set(r0))]
        res[f"{d}|{sc}|{eta:g}"] = dict(strongest=best, ratio=float(np.exp(m)), ci=(float(np.exp(lo)), float(np.exp(hi))), n=len(lr),
                                       win=bool(hi < 0), R2_vs_R0=float(np.exp(np.mean(lr0))) if lr0 else None,
                                       R2_vs_LGB_HUBER=float(gm(list(r2.values())) / g["LGB_HUBER"]))
    wins += res[f"{d}|yonly|0.05"]["win"]; clean[d] = res[f"{d}|clean|0"]["ratio"]
clean_gm = gm(list(clean.values()))
r2div = [r for r in ok if r["arm"] == "R2" and r["divergent"]]
r2bad = [r for r in bad if "R2" in json.dumps(r.get("unit", r))]
div_all = {a: sum(r["divergent"] for r in ok if r["arm"] == a) for a in ARMS}
gate = dict(wins_yonly5=f"{wins}/{len(DATA)}", c_win=wins >= 2, clean_ratio_per_data=clean, clean_geomean_ratio=clean_gm,
            c_clean=clean_gm <= 1.05, R2_divergent=len(r2div), R2_nonrow=len(r2bad), c_div=len(r2div) == 0 and len(r2bad) == 0)
verdict = "PASS" if gate["c_win"] and gate["c_clean"] and gate["c_div"] else "FAIL"
extra = dict(per_cell=res, divergent_by_arm=div_all, nonrow=len(bad),
             fit_s_median={a: float(np.median([r["fit_s"] for r in ok if r["arm"] == a])) for a in ARMS},
             rank_R2={k: sum(1 for r in ok if r["arm"] == "R2" and r.get("rank") == k) for k in sorted({r.get("rank") for r in ok if r["arm"] == "R2"}, key=str)})
L += ["", "## Gate", "", "```", json.dumps(gate, indent=1), "```", "", "## Per cell (R2 vs strongest baseline; t-interval of ratio)", "", "```", json.dumps(extra, indent=1, default=str), "```", "", f"**Verdict: {verdict}**"]
(HERE / "B3_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(job_id="B3-SEMISYNTH-REAL", verdict=verdict, gate=gate, extra=extra), open(HERE / "verdict.json", "w"), indent=1, default=str)
print(verdict, json.dumps(gate))
