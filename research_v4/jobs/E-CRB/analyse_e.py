"""E1/E2 analysis per the locked protocols. usage: python analyse_e.py {e1,e2} raw/e_*.jsonl"""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from research_v3.lib.common import wilson, paired_ci
phase, files = sys.argv[1], sys.argv[2:]
R = [json.loads(l) for f in files for l in open(f)]; ok = [r for r in R if r.get("status") == "ROW"]; fails = len(R) - len(ok)
noop = all(r["noop_equal"] and r["finite"] for r in ok)
harm = lambda r, k="rmse_crb": r["steps"] > 0 and r[k] > r["rmse_base"]
J = lambda o: o.item() if hasattr(o, "item") else str(o)
L = [f"# {'E1-NULL-CALIBRATION' if phase == 'e1' else 'E2-POSITIVE-CONTROLS'} tables", "", f"rows {len(R)}; ROW {len(ok)}; failures {fails}", ""]
if phase == "e1":
    P, T = [r for r in ok if r["kind"] == "perm"], [r for r in ok if r["kind"] == "teach"]
    a, h, ht = sum(r["steps"] > 0 for r in P), sum(harm(r) for r in P), sum(harm(r) for r in T)
    g = dict(perm_units=len(P), perm_any_step=a, perm_any_wilson=wilson(a, len(P)), c1=len(P) == 400 and wilson(a, len(P))[1] <= .05,
             perm_harmful=h, perm_harm_wilson=wilson(h, len(P)), c2=wilson(h, len(P))[1] <= .03,
             teach_units=len(T), teach_harmful=ht, teach_harm_wilson=wilson(ht, len(T)), c3=len(T) == 208 and wilson(ht, len(T))[1] <= .05,
             failures=fails, noop_ok=noop, c4=fails == 0 and noop)
    verdict = "PASS" if all(g[k] for k in ("c1", "c2", "c3", "c4")) else "FAIL"
    L += ["| kind | task | n | units | any step | harmful | uncert. harmful | mean steps | CRB/base | CRB/LGB_full |", "|---|---|---|---|---|---|---|---|---|---|"]
    for kind, rs_k in (("perm", P), ("teach", T)):
        for t in sorted({r["task"] for r in rs_k}):
            for n in (500, 2000):
                rs = [r for r in rs_k if r["task"] == t and r["unit"][2] == n]
                if not rs: continue
                L.append(f"| {kind} | {t} | {n} | {len(rs)} | {sum(r['steps'] > 0 for r in rs)} | {sum(harm(r) for r in rs)} | "
                         f"{sum(r['proposed'] > 0 and r['rmse_uncert'] > r['rmse_base'] for r in rs)} | {np.mean([r['steps'] for r in rs]):.2f} | "
                         f"{np.mean([r['rmse_crb'] / r['rmse_base'] for r in rs]):.4f} | {np.mean([r['rmse_crb'] / r['rmse_full'] for r in rs]):.4f} |")
    extra = dict(uncert_harmful_perm=sum(r["proposed"] > 0 and r["rmse_uncert"] > r["rmse_base"] for r in P),
                 uncert_harmful_teach=sum(r["proposed"] > 0 and r["rmse_uncert"] > r["rmse_base"] for r in T),
                 teach_any_step=sum(r["steps"] > 0 for r in T),
                 teach_log_crb_vs_base=paired_ci([np.log(r["rmse_crb"] / r["rmse_base"]) for r in T]),
                 log_crb_vs_full_all=paired_ci([np.log(r["rmse_crb"] / r["rmse_full"]) for r in ok]),
                 step_kinds=Counter(k for r in ok for k in r["kinds"]), fit_s_median=float(np.median([r["fit_s"] for r in ok])),
                 fit_s_max=float(max(r["fit_s"] for r in ok)))
else:
    FAM = {"lin": "LIN", "pair": "PAIR", "extrap": "LIN", "sin": "SHAPE"}
    ratio = {s: {n: float(np.mean([r["rmse_crb"] / r["rmse_base"] for r in ok if r["task"] == s and r["unit"][2] == n]))
                 for n in (500, 2000, 5000)} for s in FAM}
    k2 = [(r["task"], k) for r in ok if r["unit"][2] == 2000 for k in r["kinds"]]
    fam = sum(FAM[s] == k for s, k in k2) / max(len(k2), 1)
    g = dict(ratio_n2000={s: ratio[s][2000] for s in FAM}, c1=sum(ratio[s][2000] <= .95 for s in FAM) >= 3,
             steps_n2000=len(k2), family_share=fam, c2=len(k2) > 0 and fam >= .70, failures=fails, noop_ok=noop, c3=fails == 0 and noop)
    verdict = "PASS" if all(g[k] for k in ("c1", "c2", "c3")) else "FAIL"
    L += ["| structure | n | CRB/base | CRB/LGB_full | uncert/base | mean steps | kinds |", "|---|---|---|---|---|---|---|"]
    for s in FAM:
        for n in (500, 2000, 5000):
            rs = [r for r in ok if r["task"] == s and r["unit"][2] == n]
            L.append(f"| {s} | {n} | {ratio[s][n]:.4f} | {np.mean([r['rmse_crb'] / r['rmse_full'] for r in rs]):.4f} | "
                     f"{np.mean([r['rmse_uncert'] / r['rmse_base'] for r in rs]):.4f} | {np.mean([r['steps'] for r in rs]):.1f} | "
                     f"{dict(Counter(k for r in rs for k in r['kinds']))} |")
    extra = dict(ratio=ratio, harmful=sum(harm(r) for r in ok),
                 log_crb_vs_full=paired_ci([np.log(r["rmse_crb"] / r["rmse_full"]) for r in ok if r["unit"][2] == 2000]),
                 fit_s_median=float(np.median([r["fit_s"] for r in ok])))
L += ["", "## Gate", "", "```", json.dumps(g, indent=1, default=J), "```", "", "## Extra", "", "```", json.dumps(extra, indent=1, default=J), "```", "", f"**Verdict: {verdict}**"]
D = ROOT / "research_v4/jobs" / ("E1-NULL-CALIBRATION" if phase == "e1" else "E2-POSITIVE-CONTROLS")
(D / ("E1_TABLES.md" if phase == "e1" else "E2_TABLES.md")).write_text("\n".join(L) + "\n")
json.dump(dict(job_id=D.name, verdict=verdict, gate=g, extra=extra), open(D / "verdict.json", "w"), indent=1, default=J)
print(verdict, json.dumps(g, default=J))
