"""D4 analysis: mechanical encoding of the locked protocol.md gate. usage: python analyse_d4.py raw/d4_*.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v3.lib.common import paired_ci
J = lambda o: o.item() if hasattr(o, "item") else str(o)
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]; ok = [r for r in R if r["status"] == "ROW"]
ARMS = ["B0", "M1", "M2_800_50", "LGB"]; M2 = "M2_800_50"
fin = lambda r, a: r[a].get("finite") and r[a]["loss"] is not None
cells = sorted({(r["unit"][0], r["unit"][2]) for r in ok})
L = ["# D4-ARD-FRESH-DEV tables", "", f"rows {len(R)}; ROW {len(ok)}; M1 timeouts {sum(r['M1'].get('timeout', False) for r in ok)}", "",
     "| task | n | B0 | M1 (finished) | M2 | LGB | M2/B0 | M2<B0 | time B0 | M1 | M2 | LGB |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
win = 0
for c in cells:
    rs = [r for r in ok if (r["unit"][0], r["unit"][2]) == c]
    mean = {a: np.mean([r[a]["loss"] for r in rs if fin(r, a)]) if any(fin(r, a) for r in rs) else float("nan") for a in ARMS}
    nm1 = sum(fin(r, "M1") for r in rs); w = mean[M2] < mean["B0"]; win += w
    t = {a: np.mean([r[a]["time_s"] for r in rs]) for a in ARMS}
    L.append(f"| {c[0]} | {c[1]} | {mean['B0']:.5g} | {mean['M1']:.5g} ({nm1}/5) | {mean[M2]:.5g} | {mean['LGB']:.5g} | {mean[M2]/mean['B0']:.3f} | {w} | "
             + " | ".join(f"{t[a]:.1f}" for a in ARMS) + " |")
lr = [np.log(r[M2]["loss"] / r["B0"]["loss"]) for r in ok]
task_med = {t: float(np.median([r[M2]["loss"] / r["B0"]["loss"] for r in ok if r["unit"][0] == t])) for t in sorted({c[0] for c in cells})}
T = lambda a: sum(r[a]["time_s"] for r in ok)   # M1 timeouts already recorded at 300 s
m1 = [np.log(r[M2]["loss"] / r["M1"]["loss"]) for r in ok if fin(r, "M1")]; ci_m1 = paired_ci(m1)
lgb = paired_ci([np.log(r[M2]["loss"] / r["LGB"]["loss"]) for r in ok])
g = dict(cells_won=f"{win}/{len(cells)}", c1=win >= 6, logratio_M2_B0=paired_ci(lr), c2=paired_ci(lr)[2] < 0,
         task_median_ratio=task_med, c3=all(v <= 1.05 for v in task_med.values()), time_M2_B0=T(M2) / T("B0"), c4=T(M2) / T("B0") <= 1.5,
         time_M2_M1=T(M2) / T("M1"), logratio_M2_M1_finished=ci_m1, n_M1_finished=len(m1),
         c5_m1=T(M2) <= .67 * T("M1") or (ci_m1[0] <= np.log(1.02) and ci_m1[2] <= np.log(1.05)),
         logratio_M2_LGB=lgb, c5_lgb=lgb[0] < 0)
g["c5"] = g["c5_m1"] and g["c5_lgb"]
if not g["c1"] or not g["c2"] or not g["c3"]: verdict = "FAIL"
elif not (g["c4"] and g["c5"]): verdict = "INCONCLUSIVE"
else: verdict = "PASS"
extra = dict(time_total={a: T(a) for a in ARMS}, rss_peak_mb=max(r.get("rss_peak_mb", 0) for r in ok),
             logratio_LGB_B0=paired_ci([np.log(r["LGB"]["loss"] / r["B0"]["loss"]) for r in ok]))
L += ["", "## Gate", "", "```", json.dumps(g, indent=1, default=J), "```", "", "```", json.dumps(extra, indent=1, default=J), "```", "", f"**Verdict: {verdict}**"]
(HERE / "D4_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(job_id="D4-ARD-FRESH-DEV", verdict=verdict, gate=g, extra=extra), open(HERE / "verdict.json", "w"), indent=1, default=J)
print(verdict, json.dumps(g, default=J)); print(json.dumps(extra, default=J))
