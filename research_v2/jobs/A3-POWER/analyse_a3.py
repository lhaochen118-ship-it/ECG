import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict

R = [json.loads(l) for l in open(HERE / "raw/s1.jsonl")]
M = ["grid", "fixed", "agrapa", "ons", "ebcs", "seqfix"]
null = [r for r in R if r["delta"] == 0]
calib = {m: all(calibrated(r[k], r["R"]) for r in null if r["method"] == m for k in ("rej50", "rej100")) for m in M}
t1 = [[f"{r['sizes']}/icc{r['icc']}", r["method"], rate(r["rej50"], r["R"]), rate(r["rej100"], r["R"])] for r in null]
alt = [r for r in R if r["delta"] == .2]
pw = {m: np.mean([r["rej100"] / r["R"] for r in alt if r["method"] == m]) for m in M}
n80 = {m: np.median([r["n80"] if r["n80"] is not None else 401 for r in alt if r["method"] == m]) for m in M if m != "seqfix"}
t2 = [[f"{r['sizes']}/icc{r['icc']}/d{r['delta']}", r["method"], rate(r["rej50"], r["R"]), rate(r["rej100"], r["R"]), r["n80"], r["median_stop"]]
      for r in R if r["delta"] > 0]
best = None; res = {}
for m in M:
    if m == "grid": continue
    gain = pw[m] - pw["grid"]; red = (1 - n80[m] / n80["grid"]) if m in n80 else None
    ok = calib[m] and (gain >= .15 or (red is not None and red >= .25))
    res[m] = dict(calibrated=bool(calib[m]), power_gain_pp=round(100 * float(gain), 1), n80_reduction=None if red is None else round(float(red), 3), passes=bool(ok))
verdict = "PASS" if any(v["passes"] for v in res.values()) else "FAIL"
md = ["# A3-POWER S1 tables", "", "## Null (delta = 0): false rejections (Wilson 95% CI)", md_table(["cell", "method", "G=50", "G=100"], t1),
      "", "## Alternatives", md_table(["cell", "method", "power G=50", "power G=100", "N80", "median stop"], t2), "",
      f"Mean power at G=100, delta=.2: " + ", ".join(f"{m} {pw[m]:.3f}" for m in M), "",
      "Median N80 (delta=.2; 401 = not reached by 400): " + ", ".join(f"{m} {v}" for m, v in n80.items()), "",
      "Gate per method: " + json.dumps(res), "", f"**Verdict: {verdict}**"]
(HERE / "A3_TABLES.md").write_text("\n".join(md) + "\n")
write_verdict(HERE / "verdict.json", "A3-POWER", verdict, stage="S1", calibrated=calib, power_g100_d02=pw, n80_median=n80, per_method=res)
print(verdict, json.dumps(res))
