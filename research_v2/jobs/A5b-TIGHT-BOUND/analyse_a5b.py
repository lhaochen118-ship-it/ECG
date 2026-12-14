"""A5b dev analysis -> A5b_TABLES.md, verdict.json (gate in protocol.md)."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, write_verdict
from research_v2.lib.eproc import wilson

R = [json.loads(l) for l in open(HERE / "raw/dev.jsonl")]
ok = [r for r in R if r["status"] == "ROW"]; fail = [r for r in R if r["status"] != "ROW"]
tasks = sorted({r["slug"] for r in ok})
L = ["# A5b-TIGHT-BOUND dev tables", "", f"Rows {len(R)}, implementation failures {len(fail)}", "",
     "| task | scen | seeds | GV | SR agrapa | FS agrapa | promote (SR&FS) | FS grid | FS participant (grid) | inc-only promote | median gainC_anc rel | lossC inc/cand/anc | lossP inc/cand/anc | worst inc/cand/anc | rho(size, loss_cand) |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
eval_tasks, eff, harm_flag = [], [], []
for t in tasks:
    for sc in ("real", "xnull"):
        rs = [r for r in ok if r["slug"] == t and r["scen"] == sc]; n = len(rs)
        if not n: continue
        sr = sum(r["C_agrapa_inc"] for r in rs); fs = sum(r["C_agrapa_anc"] for r in rs)
        pr = [r for r in rs if r["C_agrapa_inc"] and r["C_agrapa_anc"]]
        rel = [r["gainC_anc"] / r["lossC_anc"] for r in pr]
        med = float(np.median(rel)) if rel else float("nan")
        m = lambda k: np.mean([r[k] for r in rs])
        L.append(f"| {t} | {sc} | {n} | {rs[0]['GV']} | {sr}/{n} | {fs}/{n} | {len(pr)}/{n} | {sum(r['C_grid_anc'] for r in rs)}/{n} | "
                 f"{sum(r['P_grid_anc'] for r in rs)}/{n} | {sr}/{n} | {med:.3f} | {m('lossC_inc'):.4g}/{m('lossC_cand'):.4g}/{m('lossC_anc'):.4g} | "
                 f"{m('lossP_inc'):.4g}/{m('lossP_cand'):.4g}/{m('lossP_anc'):.4g} | {m('worst_inc'):.4g}/{m('worst_cand'):.4g}/{m('worst_anc'):.4g} | "
                 f"{np.nanmean([r['size_loss_rho_cand'] for r in rs if r['size_loss_rho_cand'] is not None]):.2f} |")
        if sc == "real":
            if rs[0]["GV"] >= 20 and not [f for f in fail if f["unit"][0] == t]: eval_tasks.append(t)
            h = sum(any(x for x in r["harm_inc"] if x) for r in pr)
            if pr and h / len(pr) > .25: harm_flag.append(t)
            if len(pr) >= .5 * n and rel and med >= .02: eff.append(t)
xn = [r for r in ok if r["scen"] == "xnull"]
fs_a = sum(r["C_agrapa_anc"] for r in xn); fs_g = sum(r["C_grid_anc"] for r in xn)
g2 = wilson(fs_a, len(xn))[0] <= .05 and fs_a <= 4
g = dict(evaluable=eval_tasks, g1=len(eval_tasks) >= 3, xnull_FS_agrapa=f"{fs_a}/{len(xn)}", xnull_FS_grid=f"{fs_g}/{len(xn)}",
         g2=bool(g2), harm_flagged=harm_flag, g3=not harm_flag, effect_tasks=eff, g4=len(eff) >= 2,
         xnull_incumbent_only_promote=f"{sum(r['C_agrapa_inc'] for r in xn)}/{len(xn)}")
verdict = "PASS" if all([g["g1"], g["g2"], g["g3"], g["g4"]]) else ("FAIL" if not all([g["g1"], g["g2"], g["g3"]]) else "INCONCLUSIVE")
L += ["", f"Gate: {json.dumps(g)}", "", f"**Verdict: {verdict}**"]
open(HERE / "A5b_TABLES.md", "w").write("\n".join(L) + "\n")
write_verdict(HERE / "verdict.json", "A5b-TIGHT-BOUND", verdict, gate=g, failures=len(fail))
print(verdict, json.dumps(g))
