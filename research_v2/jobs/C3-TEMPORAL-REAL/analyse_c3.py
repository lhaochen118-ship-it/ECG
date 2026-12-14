import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict
R = [json.loads(l) for l in open(HERE / "raw/c3.jsonl")]; M = ["D10", "block", "route2", "route1"]
rows = [[r["task"], r["units_V"], round(r["rho_hat_D"], 3), round(r["rho_Z_V"], 3), f"{r['mean_Z']:+.4f}", m, rate(r["null"][m]["rej"], 500),
         rate(r["power"][m]["rej"], 500), r["power"][m]["median_stop"], f"{r['real'][m]['reject']} @{r['real'][m]['stop']}"] for r in R for m in M]
res = {}
for m in ("route1", "route2"):
    cal = all(calibrated(r["null"][m]["rej"], 500) for r in R)
    better = sum(r["power"][m]["rej"] > r["power"]["block"]["rej"] or r["power"][m]["median_stop"] < r["power"]["block"]["median_stop"] for r in R)
    res[m] = dict(calibrated_all=cal, tasks_better_than_block=better, passes=cal and better >= 2)
d10_mis = [r["task"] for r in R if not calibrated(r["null"]["D10"]["rej"], 500)]
verdict = "PASS" if any(v["passes"] for v in res.values()) else "FAIL"
md = ["# C3-TEMPORAL-REAL tables (development)", "", md_table(["task", "units", "rho_hat(D)", "rho(V, after)", "mean Z (real)", "method", "null false alarms",
      "power (delta=.2 sd)", "median stop", "real decision"], rows), "", f"D10 miscalibrated on: {d10_mis}", "", f"Gate: {json.dumps(res)}", "", f"**Verdict: {verdict}**"]
(HERE / "C3_TABLES.md").write_text("\n".join(md) + "\n")
write_verdict(HERE / "verdict.json", "C3-TEMPORAL-REAL", verdict, stage="W2-dev", per_method=res, d10_miscalibrated=d10_mis)
print(verdict, res, d10_mis)
