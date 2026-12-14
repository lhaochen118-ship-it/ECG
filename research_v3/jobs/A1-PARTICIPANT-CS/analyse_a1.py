"""A1 S1 analysis per protocol.md. usage: python analyse_a1.py raw/s1_*.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v3.lib.common import wilson
J = lambda o: o.item() if hasattr(o, "item") else str(o)
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
CAND, BASE = ["EBCS", "CATONI_U", "RATIO_JOINT"], ["PEP_grid", "PEP_agrapa"]
order = ["PEP_grid", "PEP_agrapa", "EBCS", "CATONI_U", "RATIO_JOINT", "CLUSTER_agrapa"]
L = ["# A1-PARTICIPANT-CS S1 tables", "", "Rejection of H0: ΔP ≤ 0 by G (count/R, Wilson 95%); cover = two-sided CS covers ΔP at G; width = mean CS width at G.", ""]
L += ["| design | hyp | ΔP | ΔC | G | " + " | ".join(order) + " |", "|" + "---|" * (5 + len(order))]
valid, cover_ok, gain = {c: True for c in CAND}, {c: True for c in CAND}, {c: [] for c in CAND}
for r in sorted(R, key=lambda r: (r["design"], r["hyp"])):
    null = r["hyp"] in ("nullP", "reversal")
    for G in (50, 100):
        cells = []
        for m in order:
            x = r["res"].get(m)
            if x is None: cells.append("n/a"); continue
            k = x[f"rej0_G{G}"]; lo, hi = wilson(k, r["R"])
            s = f"{k}/{r['R']} [{lo:.3f},{hi:.3f}]"
            if m != "CLUSTER_agrapa": s += f" cov {x[f'cover_G{G}'] / r['R']:.3f} w {x[f'width_G{G}']:.3f}"
            if r["hyp"] == "reversal": s += f" neg {x[f'rejneg_G{G}']}"
            cells.append(s)
        L.append(f"| {r['design']} | {r['hyp']} | {r['dP']:.3f} | {r['dC']:.3f} | {G} | " + " | ".join(cells) + " |")
    if r["neg_control"]: continue
    for c in CAND:
        x = r["res"].get(c)
        if x is None: continue
        if null and wilson(x["rej0_G100"], r["R"])[1] > .05: valid[c] = False
        bases = [r["res"][b] for b in BASE if b in r["res"]]
        if bases:
            if x["cover_G100"] < r["res"]["PEP_grid"]["cover_G100"] - .02 * r["R"]: cover_ok[c] = False
            if not null:
                bp = max(b["rej0_G100"] for b in bases) / r["R"]; bw = min(b["width_G100"] for b in bases)
                bcov = max(b["cover_G100"] for b in bases)
                dpow = x["rej0_G100"] / r["R"] - bp; dwid = x["width_G100"] / bw - 1
                gain[c].append(dict(cell=f"{r['design']}/{r['hyp']}", dpow=dpow, dwidth=dwid,
                                    ok=bool(dpow >= .10 or (dwid <= -.20 and x["cover_G100"] >= bcov - 1e-9))))
summ = {c: dict(valid_all_nulls=valid[c], coverage_ok=cover_ok[c], gains=gain[c], any_gain=any(g["ok"] for g in gain[c]),
                mean_dpow=float(np.mean([g["dpow"] for g in gain[c]])) if gain[c] else None) for c in CAND}
passing = [c for c in CAND if summ[c]["valid_all_nulls"] and summ[c]["coverage_ok"] and summ[c]["any_gain"]]
top2 = sorted(passing, key=lambda c: -summ[c]["mean_dpow"])[:2]
verdict = "PASS" if passing else "FAIL"
neg = {f"{r['hyp']}": {m: f"{x['rej0_G100']}/{r['R']}" for m, x in r["res"].items()} for r in R if r["neg_control"]}
L += ["", "## Screen gate", "", "```", json.dumps(summ, indent=1, default=J), "```", "", f"Negative control (pareto, wrong assumptions) rej by G=100: {json.dumps(neg)}",
      "", f"S2 shortlist: {top2}", "", f"**Verdict (S1 screen): {verdict}**"]
(HERE / "A1_S1_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(job_id="A1-PARTICIPANT-CS", stage="S1", verdict=verdict, s2_shortlist=top2, screen=summ, negative_control=neg), open(HERE / "verdict_s1.json", "w"), indent=1, default=J)
print(verdict, top2, {c: (summ[c]["valid_all_nulls"], summ[c]["coverage_ok"], summ[c]["any_gain"], summ[c]["mean_dpow"]) for c in CAND})
