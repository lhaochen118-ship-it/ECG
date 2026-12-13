import json, sys
from pathlib import Path
import numpy as np
from scipy import stats
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import write_verdict
R = [json.loads(l) for l in open(HERE / "raw/dev.jsonl")]; ok = [r for r in R if r["status"] == "ROW"]
from sim_x3b import STREAMS, ARMS, SEEDS
v = {(r["stream"], r["arm"], r["seed"]): r for r in ok}
L = ["# X3b-DETECT-RESTORE dev tables", "", f"failures {len(R) - len(ok)}", "", "| stream | " + " | ".join(ARMS) + " | DR−B3 (95% CI) | DR alarms (false) |", "|" + "---|" * (len(ARMS) + 3)]
win_b3, win_al, t05 = 0, 0, None
for s in STREAMS:
    m = {a: np.mean([v[(s, a, sd)]["cum_logloss"] for sd in SEEDS]) for a in ARMS}
    d = np.array([v[(s, "DR", sd)]["cum_logloss"] - v[(s, "B3", sd)]["cum_logloss"] for sd in SEEDS])
    ci = d.mean() + np.array([-1, 1]) * stats.t.ppf(.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
    al = [v[(s, "DR", sd)]["alarms"] for sd in SEEDS]; fa = sum(v[(s, "DR", sd)]["false_alarms"] for sd in SEEDS)
    L.append(f"| {s} | " + " | ".join(f"{m[a]:.4f}" for a in ARMS) + f" | {d.mean():+.4f} ({ci[0]:+.4f}, {ci[1]:+.4f}) | {al} ({fa}) |")
    if s != "T05":
        win_b3 += ci[1] < 0; win_al += m["DR"] < m["DF-always"]
    else: t05 = m["DR"] / m["B3"]
worse = sum(1 for s in STREAMS[:4] if (lambda d: d.mean() - stats.t.ppf(.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)))(np.array([v[(s, "DR", sd)]["cum_logloss"] - v[(s, "B3", sd)]["cum_logloss"] for sd in SEEDS])) > 0)
g = dict(DR_worse_B3_drift=int(worse), DR_vs_DF={s: float(np.mean([v[(s, "DR", sd)]["cum_logloss"] - v[(s, "DF", sd)]["cum_logloss"] for sd in SEEDS])) for s in STREAMS}, DR_beats_B3_drift=int(win_b3), DR_beats_always=int(win_al), T05_ratio=float(t05))
verdict = "PASS" if (win_b3 >= 3 and t05 <= 1.01 and win_al >= 2) else ("FAIL" if (win_b3 <= 1 or t05 > 1.01) else "INCONCLUSIVE")
L += ["", f"Gate {json.dumps(g)}", "", f"**Verdict: {verdict}**"]
open(HERE / "X3b_TABLES.md", "w").write("\n".join(L) + "\n"); write_verdict(HERE / "verdict.json", "X3b-DETECT-RESTORE", verdict, gate=g)
print(verdict, g)
