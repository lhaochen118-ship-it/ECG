"""B1 / B2 analyses per protocols. usage: python analyse_b3.py {b1,b2} raw1.jsonl [raw2 ...]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import stats
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
J = lambda o: o.item() if hasattr(o, "item") else str(o)
phase = sys.argv[1]; R = [json.loads(l) for f in sys.argv[2:] for l in open(f)]
ok = [r for r in R if r["status"] == "ROW"]; fails = [r["unit"] for r in R if r["status"] != "ROW"]
key = lambda r: (r["scen"], r["eta"], r["n"], r["d"], r["seed"])
by = {}
for r in ok: by.setdefault(key(r), {})[r["arm"]] = r


def tci(x, level=.95):
    x = np.asarray(x, float); m = x.mean(); h = stats.t.ppf(.5 + level / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return float(m), float(m - h), float(m + h)


def gm(rows, arm): return float(np.exp(np.mean([np.log(r[arm]["mse"]) for r in rows])))


if phase == "b1":
    M1, BASE = ["R0", "R2"], ["SMAVE", "RMAVE", "MLP-OPG", "LGB"]
    out_dir = ROOT / "research_v3/jobs/B1-RESPONSE-CONTAM"
    regimes = sorted({(k[0], k[1], k[3]) for k in by})
    L = ["# B1-RESPONSE-CONTAM S1 tables", "", f"rows {len(R)}, failures/timeouts {len(fails)} {fails[:5]}", "",
         "| regime (scen, eta, d) | units | " + " | ".join(M1 + BASE) + " | strongest base | R0/base (95% t) | R2/base (95% t) |", "|" + "---|" * (len(M1 + BASE) + 5)]
    res = {}
    for sc, eta, d in regimes:
        rows = [v for k, v in by.items() if (k[0], k[1], k[3]) == (sc, eta, d) and all(a in v for a in M1 + BASE)]
        g = {a: gm(rows, a) for a in M1 + BASE}; sb = min(BASE, key=g.get)
        cmp = {a: tci([np.log(v[a]["mse"] / v[sb]["mse"]) for v in rows]) for a in M1}
        res[(sc, eta, d)] = dict(units=len(rows), gm=g, base=sb, cmp=cmp, win={a: cmp[a][2] < 0 for a in M1})
        f = lambda c: f"{np.exp(c[0]):.2f} ({np.exp(c[1]):.2f}–{np.exp(c[2]):.2f})"
        L.append(f"| {sc} {eta} d={d} | {len(rows)} | " + " | ".join(f"{g[a]:.3f}" for a in M1 + BASE) + f" | {sb} | {f(cmp['R0'])} | {f(cmp['R2'])} |")
    clean = [v for k, v in by.items() if k[0] == "clean" and "R0" in v and "R2" in v]
    deg = {a: float(np.exp(np.mean([np.log(v[a]["mse"] / v["R0"]["mse"]) for v in clean]))) for a in M1}
    div = {a: sum(v[a]["divergent"] for v in by.values() if a in v) for a in M1 + BASE}
    ywins = {a: sum(res[r]["win"][a] for r in res if r[0] == "yonly") for a in M1}
    other = {sc: {a: sum(res[r]["win"][a] for r in res if r[0] == sc) for a in M1} for sc in ("xonly", "joint", "t3", "clean")}
    pas = [a for a in M1 if ywins[a] >= 2 and deg[a] <= 1.05 and div[a] == 0]
    verdict = "PASS" if pas and not fails else ("RESTRICTED" if any(other[s][a] for s in ("xonly", "joint") for a in M1) else "FAIL")
    g = dict(yonly_wins_of4=ywins, other_regime_wins=other, clean_degradation_vs_R0=deg, divergences=div, passing_arms=pas, failures=len(fails))
    cap = {a: float(np.mean([v[a]["capture"] for v in by.values() if a in v and "capture" in v[a]])) for a in M1 + BASE if a != "LGB"}
    fit = {a: float(np.median([v[a]["fit_s"] for v in by.values() if a in v])) for a in M1 + BASE}
    L += ["", f"Mean capture {json.dumps(cap, default=J)}", f"Median fit s {json.dumps(fit, default=J)}", "", "```", json.dumps(g, indent=1, default=J), "```", "", f"**Verdict: {verdict}**"]
    (out_dir / "B1_TABLES.md").write_text("\n".join(L) + "\n")
    json.dump(dict(job_id="B1-RESPONSE-CONTAM", stage="S1", verdict=verdict, gate=g,
                   regimes={f"{k[0]}|{k[1]}|{k[2]}": v for k, v in res.items()}), open(out_dir / "verdict.json", "w"), indent=1, default=J)
    print(verdict, json.dumps(g, default=J))
else:
    VAR = ["ONE_RESTART", "RANK2_FIXED", "NO_EARLY_STOP", "HUBER"]
    out_dir = ROOT / "research_v3/jobs/B2-M1-MECHANISM"
    res = {}
    for cell in (("yonly", .05), ("joint", .05)):
        rows = [v for k, v in by.items() if (k[0], k[1]) == cell and all(a in v for a in ["R0x"] + VAR)]
        res[cell] = {a: tci([np.log(v[a]["mse"] / v["R0x"]["mse"]) for v in rows], 1 - .05 / 4) for a in VAR}
        res[cell]["_units"] = len(rows); res[cell]["_gm_R0x"] = gm(rows, "R0x")
    mech = [a for a in VAR if all((res[c][a][1] > 0) or (res[c][a][2] < 0) for c in res)
            and len({np.sign(res[c][a][0]) for c in res}) == 1]
    verdict = "PASS" if mech and not fails else "FAIL"
    L = ["# B2-M1-MECHANISM tables (log MSE ratio variant/R0x, mean and 98.75% t-interval)", "", f"rows {len(R)}, failures {len(fails)}", "",
         "| factor | yonly 5% | joint 5% |", "|---|---|---|"]
    for a in VAR:
        L.append(f"| {a} | " + " | ".join(f"{res[c][a][0]:+.3f} ({res[c][a][1]:+.3f}, {res[c][a][2]:+.3f})" for c in res) + " |")
    L += ["", f"units per cell {[res[c]['_units'] for c in res]}; geo-mean MSE R0x {[round(res[c]['_gm_R0x'], 4) for c in res]}", "", f"Mechanisms: {mech}", "", f"**Verdict: {verdict}**"]
    (out_dir / "B2_TABLES.md").write_text("\n".join(L) + "\n")
    json.dump(dict(job_id="B2-M1-MECHANISM", verdict=verdict, mechanisms=mech, effects={f"{c[0]}|{c[1]}": v for c, v in res.items()}), open(out_dir / "verdict.json", "w"), indent=1, default=J)
    print(verdict, mech, json.dumps({f"{c[0]}": {a: [round(x, 3) for x in res[c][a]] for a in VAR} for c in res}))
