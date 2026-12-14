"""D2 analysis per protocol.md. usage: python analyse_d2.py raw_file1.jsonl [raw_file2 ...]"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v3.lib.common import paired_ci
J = lambda o: o.item() if hasattr(o, "item") else str(o)
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
ok = [r for r in R if r["status"] == "ROW"]; fails = len(R) - len(ok)
main = [r for r in ok if r["kind"] == "main"]; seed = [r for r in ok if r["kind"] == "seed"]
BUD = ["M2_400_25", "M2_800_50", "M2_1200_75"]
cells = sorted({(r["task_id"], r["unit"][2]) for r in main})
L = ["# D2-ARD-STABILITY tables", "", f"units {len(R)} (main {len(main)}, seed {len(seed)}), failures {fails}", "",
     "| cell | n_train | B0 | M1 | " + " | ".join(BUD) + " | LGB |", "|" + "---|" * (4 + len(BUD))]
cm = {}
for t, n in cells:
    rs = [r for r in main if (r["task_id"], r["unit"][2]) == (t, n)]
    cm[(t, n)] = {a: np.mean([r[a]["loss"] for r in rs]) for a in ["B0", "M1", *BUD, "LGB"]}
    L.append(f"| {t} n={n} | {int(np.mean([r['n_train'] for r in rs]))} | " + " | ".join(f"{cm[(t, n)][a]:.4g}" for a in ["B0", "M1", *BUD, "LGB"]) + " |")
tot = lambda a: sum(r[a]["time_s"] for r in main)
gates = {}
for b in BUD:
    nonfin = sum(not r[b]["finite"] for r in main)
    lr0 = [np.log(r[b]["loss"] / r["B0"]["loss"]) for r in main if r[b]["finite"]]
    lr1 = [np.log(r[b]["loss"] / r["M1"]["loss"]) for r in main if r[b]["finite"]]
    lrl = [np.log(r[b]["loss"] / r["LGB"]["loss"]) for r in main if r[b]["finite"]]
    wins = sum(cm[c][b] < cm[c]["B0"] for c in cells)
    ci0, ci1 = paired_ci(lr0), paired_ci(lr1)
    tr, tm1 = tot(b) / tot("B0"), tot(b) / tot("M1")
    per_n = {n: float(np.median([r[b]["time_s"] / r["B0"]["time_s"] for r in main if r["unit"][2] == n])) for n in (500, 5000)}
    rss = max(r["rss_peak_mb"] for r in main)
    g = dict(wins_vs_B0=f"{wins}/{len(cells)}", logratio_B0=ci0, logratio_M1=ci1, logratio_LGB=paired_ci(lrl),
             time_ratio_B0=tr, time_ratio_M1=tm1, median_unit_time_ratio_B0=per_n, rss_peak_mb=rss, nonfinite=nonfin,
             wins_vs_M1=sum(cm[c][b] < cm[c]["M1"] for c in cells), wins_vs_LGB=sum(cm[c][b] < cm[c]["LGB"] for c in cells))
    pareto = tm1 <= .67 or (ci1[0] <= np.log(1.02) and ci1[2] <= np.log(1.05))
    g["checks"] = dict(c1=wins >= 6, c2=ci0[2] < 0, c3=tr <= 1.5, c4=rss <= 2048, c5=bool(pareto), c6=nonfin == 0 and fails == 0)
    g["pass"] = all(g["checks"].values()); gates[b] = g
passing = [b for b in BUD if gates[b]["pass"]]
chosen = None
if passing:
    best = min(gates[b]["logratio_B0"][0] for b in passing)
    chosen = [b for b in passing if gates[b]["logratio_B0"][0] <= best + np.log(1.01)][0]   # BUD is cheapest-first
if passing: verdict = "PASS"
elif not any(gates[b]["checks"]["c1"] and gates[b]["checks"]["c2"] for b in BUD): verdict = "FAIL"
else: verdict = "INCONCLUSIVE"
# seed dispersion (M2_800_50; s=0 from main units + s=1..3)
disp = []
for t in sorted({r["task_id"] for r in seed}):
    for n in (500, 5000):
        for rep in range(3):
            rs = [r for r in main if (r["task_id"], r["unit"][2], r["rep"]) == (t, n, rep)] + \
                 [r for r in seed if (r["task_id"], r["unit"][2], r["rep"]) == (t, n, rep)]
            if len(rs) < 4: continue
            loss = np.array([r["M2_800_50"]["loss"] for r in rs]); LS = np.log(np.array([r["M2_800_50"]["ls"] for r in rs]))
            from scipy.stats import spearmanr
            rho = np.mean([spearmanr(LS[i], LS[j])[0] for i in range(4) for j in range(i + 1, 4)])
            disp.append(dict(task=t, n=n, rep=rep, rmse_cv=float(loss.std() / loss.mean()), ls_logsd_median=float(np.median(LS.std(0))),
                             ls_spearman_mean=float(rho)))
stable = all(d["rmse_cv"] <= .02 for d in disp) if disp else None
L += ["", "## Gates per budget", "", "```", json.dumps(gates, indent=1, default=J), "```", "",
      "## Seed dispersion (M2_800_50, GP subsample seeds 0–3)", "", "| task | n | rep | RMSE CV | median SD log ls | mean Spearman ls |", "|---|---|---|---|---|---|"]
L += [f"| {d['task']} | {d['n']} | {d['rep']} | {d['rmse_cv']:.4f} | {d['ls_logsd_median']:.3f} | {d['ls_spearman_mean']:.3f} |" for d in disp]
L += ["", f"Stability flag (RMSE CV ≤ 2% in every seed cell): {stable}", "", f"Chosen budget: {chosen}", "", f"**Verdict: {verdict}**"]
(HERE / "D2_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(job_id="D2-ARD-STABILITY", verdict=verdict, chosen_budget=chosen, stable=stable, gates=gates), open(HERE / "verdict.json", "w"), indent=1, default=J)
print(verdict, "chosen", chosen, "stable", stable)
for b in BUD: print(b, gates[b]["checks"], "wins", gates[b]["wins_vs_B0"], "lrB0", [round(x, 3) for x in gates[b]["logratio_B0"]], "lrM1", [round(x, 3) for x in gates[b]["logratio_M1"]], "tB0 %.2f tM1 %.2f" % (gates[b]["time_ratio_B0"], gates[b]["time_ratio_M1"]))
