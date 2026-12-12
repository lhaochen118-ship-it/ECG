"""D11-S analysis per protocol.md -> D11_TABLES.md, verdict.json"""
import json, statistics as st
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
R = [json.loads(l) for l in open(H / "raw/full.jsonl")]
bad = [r for r in R if r["status"] != "ROW"]
ok = {(r["stream"], r["seed"], r["arm"]): r for r in R if r["status"] == "ROW"}
SS = ["T01", "T02", "T03", "T04", "T05"]
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-noRollback", "M1-noDetector", "M1-noReplay", "M1-fixedThr"]
seeds = sorted({k[1] for k in ok})
m = lambda s, a, f="cum_logloss": st.mean(ok[(s, k, a)][f] for k in seeds)
def ci(s, a, b, f="cum_logloss"):
    d = np.array([1 - ok[(s, k, a)][f] / ok[(s, k, b)][f] for k in seeds]); h = stats.t.ppf(.975, 2) * d.std(ddof=1) / np.sqrt(3)
    return d.mean(), d.mean() - h, d.mean() + h, bool((d > 0).all())
L = ["# D11-S tables\n", f"{len(R)} units, {len(bad)} failures.\n", "## Mean cumulative prequential logloss\n",
     "| stream | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for s in SS: L.append(f"| {s} | " + " | ".join(f"{m(s,a):.4f}" for a in ARMS) + " |")
L += ["\n## Mean forgetting (final-model loss on phase-k fresh data minus loss right after phase k)\n",
      "| stream | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for s in SS: L.append(f"| {s} | " + " | ".join(f"{m(s,a,'forgetting'):+.4f}" for a in ARMS) + " |")
L += ["\n## M1 rollbacks / alarms / adoptions per seed\n"]
for s in SS:
    L.append(f"- {s}: " + "; ".join(f"rb {ok[(s,k,'M1')]['rollbacks']} al {ok[(s,k,'M1')]['alarms']} ad {ok[(s,k,'M1')]['adoptions']}" for k in seeds))
L += ["\n## Gate\n", "| stream | best base | M1 vs best: rel. reduction [95% t-CI] all seeds | forgetting: M1 vs B3 | cum vs B3 |", "|---|---|---|---|---|"]
regimes = []
for s in SS[:4]:
    b = min(["B0", "B1", "B2", "B3"], key=lambda a: m(s, a))
    r1 = ci(s, "M1", b); fB3 = m(s, "B3", "forgetting"); fM = m(s, "M1", "forgetting")
    frel = (fB3 - fM) / abs(fB3) if fB3 != 0 else 0.0
    cvs = 1 - m(s, "M1") / m(s, "B3")
    fagree = all(ok[(s, k, "M1")]["forgetting"] < ok[(s, k, "B3")]["forgetting"] for k in seeds)
    okA = r1[0] >= 0.02 and r1[3]
    okB = fB3 > 0 and frel >= 0.10 and fagree and cvs >= -0.01
    if okA or okB: regimes.append(s)
    L.append(f"| {s} | {b} {m(s,b):.4f} | {100*r1[0]:+.1f} % [{100*r1[1]:+.1f}, {100*r1[2]:+.1f}] {r1[3]} | {100*frel:+.0f} % (B3 {fB3:+.4f}, M1 {fM:+.4f}) {fagree} | {100*cvs:+.1f} % |")
falseRB = sum(ok[("T05", k, "M1")]["n_rollbacks"] for k in seeds)
osc = max(ok[(s, k, "M1")]["n_rollbacks"] for s in SS for k in seeds)
simpler_better = all(min(m(s, "B1"), m(s, "B2"), m(s, "B3")) < m(s, "M1") for s in SS[:4])
limits = falseRB <= 1 and osc < 3
verdict = "PASS" if len(regimes) >= 2 and limits else ("FAIL" if not limits or simpler_better else "INCONCLUSIVE")
L += [f"\nFalse rollbacks on T05 (3 seeds): {falseRB} (limit 1); max rollbacks in one stream: {osc} (limit < 3).",
      f"Regimes meeting the rule: {regimes}. Simpler baseline better on all 4 drift regimes: {simpler_better}. **Verdict: {verdict}**"]
(H / "D11_TABLES.md").write_text("\n".join(L) + "\n")
json.dump({"verdict": verdict, "regimes": regimes, "false_rollbacks": falseRB, "max_rollbacks": osc,
           "simpler_better_all": simpler_better}, open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
