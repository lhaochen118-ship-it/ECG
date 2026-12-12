"""D06-S analysis per protocol.md -> D06_TABLES.md, verdict.json"""
import json, collections, statistics as st
from pathlib import Path
H = Path(__file__).parent
R = [json.loads(l) for l in open(H / "raw/full.jsonl")]
bad = [r for r in R if r["status"] != "ROW"]
ok = {(r["gen"], r["seed"], r["arm"]): r for r in R if r["status"] == "ROW"}
GENS = ["G01", "G02", "G03", "G04", "G05", "G06"]
ARMS = ["B0", "B1", "B2", "B3", "M1", "C1", "M1-noDet", "M1-noDR", "M1-noRecal", "M1-abrupt"]
seeds = sorted({k[1] for k in ok})
m = lambda g, a, f="cum_logloss": st.mean(ok[(g, s, a)][f] for s in seeds)
L = ["# D06-S tables\n", f"{len(R)} units, {len(bad)} failures.\n", "## Mean cumulative prequential logloss (3 seeds)\n",
     "| gen | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for g in GENS: L.append(f"| {g} | " + " | ".join(f"{m(g,a):.4f}" for a in ARMS) + " |")
L += ["\n## Mean ECE\n", "| gen | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
for g in GENS: L.append(f"| {g} | " + " | ".join(f"{m(g,a,'mean_ece'):.3f}" for a in ARMS) + " |")
L += ["\n## M1 alarms per seed (block, types)\n"]
for g in GENS:
    L.append(f"- {g}: " + "; ".join(f"s{s % 100}: {list(zip(ok[(g,s,'M1')]['alarms'], ok[(g,s,'M1')]['alarm_types']))}" for s in seeds))
L += ["\n## Gate (best deployable baseline among B0-B3 per generator)\n", "| gen | best base | M1 | rel. reduction | seeds agree | M1 ECE - B1 ECE |", "|---|---|---|---|---|---|"]
fam = {"covariate": ["G02", "G03"], "label": ["G04"], "concept": ["G05", "G06"]}
res = {}
for g in GENS:
    b = min(["B0", "B1", "B2", "B3"], key=lambda a: m(g, a))
    red = 1 - m(g, "M1") / m(g, b)
    agree = all(ok[(g, s, "M1")]["cum_logloss"] < ok[(g, s, b)]["cum_logloss"] for s in seeds)
    dece = m(g, "M1", "mean_ece") - m(g, "B1", "mean_ece")
    res[g] = dict(best=b, red=red, agree=agree, dece=dece)
    L.append(f"| {g} | {b} {m(g,b):.4f} | {m(g,'M1'):.4f} | {100*red:.1f} % | {agree} | {dece:+.3f} |")
fa = sum(ok[("G01", s, "M1")]["n_alarms"] for s in seeds)
ece_ok = all(r["dece"] <= 0.02 for r in res.values())
famv = {}
for f, gs in fam.items():
    if any(res[g]["red"] >= 0.05 and res[g]["agree"] for g in gs) and fa <= 1 and ece_ok: famv[f] = "PASS"
    elif fa > 1 or not ece_ok or any(m(g, "M1") > min(m(g, "B0"), m(g, "B1")) for g in gs): famv[f] = "FAIL"
    else: famv[f] = "INCONCLUSIVE"
passed = [f for f, v in famv.items() if v == "PASS"]
verdict = "PASS" if passed else ("INCONCLUSIVE" if "INCONCLUSIVE" in famv.values() else "FAIL")
L += [f"\nG01 false alarms (M1, 3 seeds): {fa} (limit 1). ECE bound holds on all generators: {ece_ok}.",
      f"Per family: {famv}. **Screen verdict: {verdict}** (no family passes -> D06-D not launched)"]
(H / "D06_TABLES.md").write_text("\n".join(L) + "\n")
json.dump({"verdict": verdict, "families": famv, "families_passed": passed, "g01_false_alarms": fa, "ece_ok": ece_ok, "per_gen": res},
          open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
