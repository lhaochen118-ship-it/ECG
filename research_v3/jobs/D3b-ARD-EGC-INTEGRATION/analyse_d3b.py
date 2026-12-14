"""D3 analysis per protocol.md. usage: python analyse_d3.py raw/d3_s1_76000000_*.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from research_v3.lib.common import wilson, paired_ci
J = lambda o: o.item() if hasattr(o, "item") else str(o)
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]; ok = [r for r in R if r["status"] == "ROW"]
fails = len(R) - len(ok)
K = lambda kind: [r for r in ok if r["kind"] == kind]
ratio = lambda r, m: r[m]["rmse"] / r[m]["rmse_mem"]
real, perm, nores, pos = K("real"), K("perm"), K("nores"), K("pos")
L = ["# D3b-ARD-EGC-INTEGRATION tables", "", f"rows {len(R)} failures {fails}; real {len(real)} perm {len(perm)} nores {len(nores)} pos {len(pos)}", "",
     "## Real tasks: RMSE per arm (mean over reps) and F+G / F ratio", "",
     "| task n | M2_S (F) | EGC(M2) | ratio | steps | EGC(M2) refit | B0_S | EGC(B0) | ratio B0 | steps B0 | LGB |", "|---|---|---|---|---|---|---|---|---|---|---|"]
task_gain = {}
for t in sorted({r["task"] for r in real}):
    rs_t = [r for r in real if r["task"] == t]; task_gain[t] = float(np.mean([ratio(r, "EGC_M2") for r in rs_t]))
    for nreq in (500, 2000):
        rs = [r for r in rs_t if r["unit"][2] == nreq]
        m = lambda a, k: np.mean([r[a][k] for r in rs])
        L.append(f"| {t} n={nreq} (actual {int(np.mean([r['n_train'] for r in rs]))}) | {m('EGC_M2','rmse_mem'):.4g} | {m('EGC_M2','rmse'):.4g} | "
                 f"{np.mean([ratio(r,'EGC_M2') for r in rs]):.3f} | {m('EGC_M2','steps'):.1f} | {m('EGC_M2','rmse_refit'):.4g} | {m('EGC_B0','rmse_mem'):.4g} | "
                 f"{m('EGC_B0','rmse'):.4g} | {np.mean([ratio(r,'EGC_B0') for r in rs]):.3f} | {m('EGC_B0','steps'):.1f} | {m('LGB','rmse'):.4g} |")
med = float(np.median([ratio(r, "EGC_M2") for r in real]))
pos_gain = {n: float(np.mean([ratio(r, "EGC_M2") for r in pos if r["n_train"] == n])) for n in sorted({r["n_train"] for r in pos})}
fany = {m: sum(r[m]["steps"] > 0 for r in perm) for m in ("EGC_M2", "EGC_B0")}
fc = {m: sum(r[m]["steps"] > 0 and r[m]["rmse"] > r[m]["rmse_mem"] for r in perm) for m in ("EGC_M2", "EGC_B0")}
hc = {m: sum(r[m]["steps"] > 0 and r[m]["rmse"] > r[m]["rmse_mem"] for r in nores) for m in ("EGC_M2", "EGC_B0")}
anyc_nores = {m: sum(r[m]["steps"] > 0 for r in nores) for m in ("EGC_M2", "EGC_B0")}
noop = all(r[m]["noop_equal"] for r in ok for m in ("EGC_M2", "EGC_B0"))
c = dict(c1_median_ratio=med, c1=med <= 1.01, task_mean_ratio=task_gain, pos_mean_ratio=pos_gain,
         c2=sum(v <= .98 for v in task_gain.values()) >= 2 or all(v <= .98 for v in pos_gain.values()),
         perm_any_step_reported=f"{fany['EGC_M2']}/{len(perm)}", perm_harmful=f"{fc['EGC_M2']}/{len(perm)}", perm_wilson=wilson(fc["EGC_M2"], len(perm)), c3=wilson(fc["EGC_M2"], len(perm))[1] <= .05,
         nores_harmful=f"{hc['EGC_M2']}/{len(nores)}", nores_wilson=wilson(hc["EGC_M2"], len(nores)), c4=wilson(hc["EGC_M2"], len(nores))[1] <= .05,
         nores_any_step=anyc_nores, c5=noop and fails == 0, b0_perm_any_step_reported=f"{fany['EGC_B0']}/{len(perm)}", b0_perm_harmful=f"{fc['EGC_B0']}/{len(perm)}", b0_nores_harmful=f"{hc['EGC_B0']}/{len(nores)}")
lr_lgb = [np.log(r["EGC_M2"]["rmse"] / r["LGB"]["rmse"]) for r in real]
lr_b0 = [np.log(r["EGC_M2"]["rmse"] / r["EGC_B0"]["rmse"]) for r in real]
lr_mem = [np.log(ratio(r, "EGC_M2")) for r in real]
extra = dict(EGC_M2_vs_LGB=paired_ci(lr_lgb), EGC_M2_vs_EGC_B0=paired_ci(lr_b0), EGC_M2_vs_M2S=paired_ci(lr_mem),
             EGC_B0_vs_B0S=paired_ci([np.log(ratio(r, "EGC_B0")) for r in real]),
             fit_s_median={m: float(np.median([r[m]["fit_s"] for r in real])) for m in ("EGC_M2", "EGC_B0")},
             pos_rmse={m: {n: float(np.mean([r[m][k] for r in pos if r["n_train"] == n])) for n in pos_gain} for m, k in (("EGC_M2", "rmse"), ("EGC_B0", "rmse"))},
             pos_lgb={n: float(np.mean([r["LGB"]["rmse"] for r in pos if r["n_train"] == n])) for n in pos_gain},
             step_kinds_real={k: sum(s == k for r in real for s in r["EGC_M2"]["kinds"]) for k in ("CONST", "LIN", "SHAPE", "PAIR")})
verdict = "PASS" if all(c[k] for k in ("c1", "c2", "c3", "c4", "c5")) else "FAIL"
L += ["", "## Gate", "", "```", json.dumps(c, indent=1, default=J), "```", "", "## Extra (reported)", "", "```", json.dumps(extra, indent=1, default=J), "```", "", f"**Verdict: {verdict}**"]
(HERE / "D3b_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(job_id="D3b-ARD-EGC-INTEGRATION", verdict=verdict, gate=c, extra=extra), open(HERE / "verdict.json", "w"), indent=1, default=J)
print(verdict, json.dumps(c, default=J)); print(json.dumps(extra, default=J))
