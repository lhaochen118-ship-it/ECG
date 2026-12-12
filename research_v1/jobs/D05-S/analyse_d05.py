"""D05-S analysis per protocol.md -> D05_TABLES.md, verdict.json"""
import json, statistics as st
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
R = [json.loads(l) for l in open(H / "raw/full.jsonl")]
bad = [r for r in R if r["status"] != "ROW"]
ok = {(r["case"], r["seed"], r["arm"]): r for r in R if r["status"] == "ROW"}
CASES = ["T01", "T02", "T03", "T04a", "T04b", "T05"]
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-noEnv", "M1-oneEnv"]
S = [0, 1, 2]
m = lambda c, a, f="worst": st.mean(ok[(c, s, a)][f] for s in S)
L = ["# D05-S tables\n", f"{len(R)} units, {len(bad)} failures: {[(r['case'], r['arm'], r.get('error','')[:60]) for r in bad]}\n",
     "## Worst-environment loss (logloss / RMSE), mean of 3\n", "| case | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for c in CASES: L.append(f"| {c} | " + " | ".join(f"{m(c,a):.4f}" for a in ARMS) + " |")
L += ["\n## Average test loss\n", "| case | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for c in CASES: L.append(f"| {c} | " + " | ".join(f"{m(c,a,'avg'):.4f}" for a in ARMS) + " |")
L += ["\n## M1 removed features per seed\n"] + [f"- {c}: {[ok[(c,s,'M1')].get('removed') for s in S]}" for c in CASES]
L += ["\n## Gate\n", "| case | best base | M1 worst rel. red. [t-CI] | seeds agree | avg degradation vs best-avg base |", "|---|---|---|---|---|"]
win = {}
for c in CASES:
    b = min(["B0", "B1", "B2", "B3"], key=lambda a: m(c, a))
    d = np.array([1 - ok[(c, s, "M1")]["worst"] / ok[(c, s, b)]["worst"] for s in S]); h = stats.t.ppf(.975, 2) * d.std(ddof=1) / np.sqrt(3)
    ba = min(["B0", "B1", "B2", "B3"], key=lambda a: m(c, a, "avg")); deg = m(c, "M1", "avg") / m(c, ba, "avg") - 1
    win[c] = bool(d.mean() >= .05 and (d > 0).all() and deg <= .02)
    L.append(f"| {c} | {b} {m(c,b):.4f} | {100*d.mean():+.1f} % [{100*(d.mean()-h):+.1f}, {100*(d.mean()+h):+.1f}] | {bool((d>0).all())} | {100*deg:+.1f} % ({ba}) |")
units = {"synthetic T01/T02": win["T01"] or win["T02"], "T04a": win["T04a"], "T04b": win["T04b"], "T05": win["T05"]}
nwin = sum(units.values()); real = any(units[k] for k in ("T04a", "T04b", "T05"))
verdict = "PASS" if nwin >= 2 and real else ("FAIL" if nwin <= 1 else "INCONCLUSIVE")
L += [f"\nDatasets meeting the rule: {units}. **Verdict: {verdict}** (FAIL = improvement on at most one dataset)"]
(H / "D05_TABLES.md").write_text("\n".join(L) + "\n")
json.dump({"verdict": verdict, "datasets": units}, open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
