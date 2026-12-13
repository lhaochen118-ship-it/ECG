import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import write_verdict
R = [json.loads(l) for l in open(HERE / "raw/dev.jsonl")]; ok = [r for r in R if r["status"] == "ROW"]
cells = sorted({(r["task_id"], r["unit"][2]) for r in ok})
L = ["# X1b-D03R-CHEAP dev tables", "", f"failures {len(R) - len(ok)}", "",
     "| cell | reps | B0 | M1 | M2 | LGB | gap closed M2 | M2 < B0 | M2 < M1 |", "|---|---|---|---|---|---|---|---|---|"]
win, gaps, tb, tm, peak = 0, [], 0.0, 0.0, 0.0
for t, n in cells:
    rs = [r for r in ok if r["task_id"] == t and r["unit"][2] == n]
    m = {a: np.mean([r[a]["loss"] for r in rs]) for a in ("B0", "M1", "M2", "LGB")}
    gap = (m["B0"] - m["M2"]) / (m["B0"] - m["LGB"]) if m["B0"] > m["LGB"] else None
    if gap is not None: gaps.append(gap)
    win += m["M2"] < m["B0"]; tb += sum(r["B0"]["time_s"] for r in rs); tm += sum(r["M2"]["time_s"] for r in rs)
    peak = max(peak, max(r["M2"]["peak_mb"] for r in rs))
    L.append(f"| {t} n={n} | {len(rs)} | {m['B0']:.4g} | {m['M1']:.4g} | {m['M2']:.4g} | {m['LGB']:.4g} | "
             f"{'no gap' if gap is None else f'{100 * gap:.0f} %'} | {m['M2'] < m['B0']} | {m['M2'] < m['M1']} |")
g = dict(cells=len(cells), M2_beats_B0=int(win), mean_gap_closed=float(np.mean(gaps)) if gaps else None,
         runtime_ratio=tm / tb, M2_peak_mb=peak)
ok_rt = g["runtime_ratio"] <= 3 and peak <= 2048
verdict = "PASS" if (win >= 6 and gaps and np.mean(gaps) >= .25 and ok_rt) else ("FAIL" if (win <= 5 or not ok_rt) else "INCONCLUSIVE")
L += ["", f"Gate {json.dumps(g)}", "", f"**Verdict: {verdict}**"]
open(HERE / "X1b_TABLES.md", "w").write("\n".join(L) + "\n"); write_verdict(HERE / "verdict.json", "X1b-D03R-CHEAP", verdict, gate=g)
print(verdict, g)
