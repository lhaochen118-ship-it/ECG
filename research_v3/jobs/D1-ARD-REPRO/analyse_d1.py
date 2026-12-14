"""D1 analysis: per unit×arm loss vs X1b raw; X1b gate recomputed on D1 rows (protocol.md)."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
key = lambda r: tuple(r["unit"])
X = {key(r): r for r in map(json.loads, open(ROOT / "research_v2/jobs/X1b-D03R-CHEAP/raw/dev.jsonl"))}
D = [json.loads(l) for l in open(HERE / "raw/d1_0.jsonl")]; ok = [r for r in D if r["status"] == "ROW"]
ARMS = ("B0", "M1", "M2", "LGB")
rel, exact = [], 0
for r in ok:
    for a in ARMS:
        x, d = X[key(r)][a]["loss"], r[a]["loss"]; rel.append(abs(d - x) / abs(x)); exact += d == x
cells = sorted({(r["task_id"], r["unit"][2]) for r in ok})
cnt = dict(M2_lt_B0=0, M2_lt_M1=0, M2_lt_LGB=0); tb = tm = tm1 = 0.0; per_n = {}
for t, n in cells:
    rs = [r for r in ok if (r["task_id"], r["unit"][2]) == (t, n)]
    m = {a: np.mean([r[a]["loss"] for r in rs]) for a in ARMS}
    cnt["M2_lt_B0"] += m["M2"] < m["B0"]; cnt["M2_lt_M1"] += m["M2"] < m["M1"]; cnt["M2_lt_LGB"] += m["M2"] < m["LGB"]
    for r in rs:
        tb += r["B0"]["time_s"]; tm += r["M2"]["time_s"]; tm1 += r["M1"]["time_s"]
        per_n.setdefault(n, []).append(r["M2"]["time_s"] / r["B0"]["time_s"])
lr = [np.log(r["M2"]["loss"] / r["B0"]["loss"]) for r in ok]
from research_v3.lib.common import paired_ci
g = dict(units=len(D), failures=len(D) - len(ok), max_rel_dev=float(max(rel)), exact=f"{exact}/{len(rel)}", **cnt,
         runtime_ratio_pooled=tm / tb, runtime_ratio_M2_M1=tm / tm1,
         median_unit_ratio={str(k): float(np.median(v)) for k, v in per_n.items()},
         mean_log_rmse_M2_B0=paired_ci(lr), rss_peak_mb=max(r["rss_peak_mb"] for r in ok))
same = (cnt["M2_lt_B0"], cnt["M2_lt_M1"], cnt["M2_lt_LGB"]) == (8, 3, 6)
verdict = "PASS" if g["failures"] == 0 and g["max_rel_dev"] <= .01 and same else "FAIL"
json.dump(dict(job_id="D1-ARD-REPRO", verdict=verdict, gate=g), open(HERE / "verdict.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(verdict, json.dumps(g, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
