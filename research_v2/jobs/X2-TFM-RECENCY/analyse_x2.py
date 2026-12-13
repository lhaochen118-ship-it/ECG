import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import write_verdict
from sim_x2 import DEV, KS, ARMS
R = [json.loads(l) for l in open(HERE / "raw/dev.jsonl")]; ok = [r for r in R if r["status"] == "ROW"]
v = {}
for r in ok: v.setdefault((r["task_id"], r["arm"], r["unit"][2]), []).append(r["loss"])
m = {k: float(np.mean(x)) for k, x in v.items()}
L = ["# X2-TFM-RECENCY dev tables", "", f"rows {len(R)}, failures {len(R) - len(ok)}, query batch sizes {sorted({r.get('query_bs') for r in ok})}", "",
     "| task | B0 | " + " | ".join(f"{a} k={k}" for k in KS for a in ARMS) + " |", "|---|---|" + "---|" * (len(KS) * len(ARMS))]
w0 = w1 = 0; rel = []
for t in DEV:
    b0 = m.get((t, "B0", 0)); L.append(f"| {t} | {b0:.4g} | " + " | ".join(f"{m.get((t, a, k), float('nan')):.4g}" for k in KS for a in ARMS) + " |")
    r1, b1 = m[(t, "R1", 2500)], m[(t, "B1", 2500)]
    w0 += r1 < b0; w1 += r1 < b1; rel.append(1 - r1 / b0)
g = dict(R1_beats_B0=int(w0), R1_beats_B1=int(w1), mean_rel_impr_vs_B0=float(np.mean(rel)))
verdict = "PASS" if (w0 >= 3 and w1 >= 3 and np.mean(rel) >= .02) else ("FAIL" if w0 <= 2 else "INCONCLUSIVE")
L += ["", f"Gate {json.dumps(g)}", "", f"**Verdict: {verdict}**"]
open(HERE / "X2_TABLES.md", "w").write("\n".join(L) + "\n"); write_verdict(HERE / "verdict.json", "X2-TFM-RECENCY", verdict, gate=g)
print(verdict, g)
