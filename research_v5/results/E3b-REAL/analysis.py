"""Pre-registered analysis for E3b-REAL (written 2026-12-15 before any E3b run). Usage: python analysis.py [smoke|screening|full]"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ARMS = ("CRB_cert", "CRB_uncert", "LGB_retrain_HS", "LGB_retrain_HSV", "LGB_tuned_HS")


def main(level="full"):
    rows = [json.loads(l) for p in sorted((D / "raw" / level).glob("*.jsonl")) for l in open(p)]
    fails = [r for r in rows if r.get("status") != "ok"]
    ok = [r for r in rows if r.get("status") == "ok" and not r.get("skipped")]
    skipped = sorted({(r["task"], str(r["n_update_req"])) for r in rows if r.get("skipped")})
    tab = defaultdict(lambda: defaultdict(list))
    meta = defaultdict(lambda: defaultdict(list))
    for r in ok:
        k = (r["task"], str(r["n_update_req"]))
        for a in ARMS:
            tab[k][a].append(r["arms"][a]["huber_gain_rel"])
            tab[k][a + "_rmse_ratio"].append(r["arms"][a]["rmse"] / r["arms"]["F_frozen"]["rmse"])
        meta[k]["certified"].append(r["certified"])
        meta[k]["t_CRB"].append(r["time_s"]["CRB"])
        meta[k]["t_HS"].append(r["time_s"]["retrain_HS"])
        meta[k]["t_tune"].append(r["time_s"]["tuned_HS"])
    for r in fails:
        k = (r.get("task"), str(r.get("n_update_req")))
        tab[k]["CRB_cert"].append(0.0)
    summ = {}
    for k in sorted(tab):
        s = {a: float(np.median(v)) for a, v in tab[k].items()}
        s["n_seeds"] = len(tab[k]["CRB_cert"])
        s["cert_rate"] = float(np.mean(meta[k]["certified"])) if meta[k]["certified"] else None
        for t in ("t_CRB", "t_HS", "t_tune"):
            s["median_" + t] = float(np.median(meta[k][t])) if meta[k][t] else None
        summ[f"{k[0]}|n={k[1]}"] = s
    prim = {k[0]: summ[f"{k[0]}|n={k[1]}"] for k in tab if k[1] == "full"}
    full = level == "full"
    verdict = {}
    if prim:
        med = np.array([v["CRB_cert"] for v in prim.values()])
        rng = np.random.default_rng(0)
        boots = [np.mean(rng.choice(med, len(med))) for _ in range(10_000)]
        a = float(np.median(med)) > 0
        b = int((med > 0).sum()) >= 6
        c = bool(np.all(med >= -0.05))
        dom_hs = sum(v["LGB_retrain_HS"] >= v["CRB_cert"] for v in prim.values())
        dom_tu = sum(v["LGB_tuned_HS"] >= v["CRB_cert"] for v in prim.values())
        gate = dict(n_tasks=len(med), median_of_task_medians=float(np.median(med)), n_positive=int((med > 0).sum()),
                    min_task_median=float(med.min()), mean_task_median=float(med.mean()),
                    boot95_mean=[float(np.quantile(boots, .025)), float(np.quantile(boots, .975))],
                    a_median_pos=a, b_6of8=b, c_no_worse_5pct=c,
                    retrain_HS_ge_CRB_tasks=dom_hs, tuned_HS_ge_CRB_tasks=dom_tu,
                    practical_advantage=not (dom_hs >= 6 or dom_tu >= 6))
        summ["E3_gate"] = gate
        verdict["E3b-01"] = ("PASS" if (a and b and c) else "FAIL") if full else "SCREEN"
        verdict["practical_advantage_vs_retrain"] = gate["practical_advantage"]
    # pre-registered safety red flag (any level): a (task, size) cell with >= 3 certified seeds whose median certified
    # T gain (over certified seeds only) is < -0.05  ->  RED_FLAG (stop; no full run if seen at screening).
    flags = []
    for r_k in sorted(tab):
        cert_g = [r["arms"]["CRB_cert"]["huber_gain_rel"] for r in ok
                  if (r["task"], str(r["n_update_req"])) == r_k and r["certified"]]
        if len(cert_g) >= 3 and float(np.median(cert_g)) < -0.05:
            flags.append(dict(cell=f"{r_k[0]}|n={r_k[1]}", n_cert=len(cert_g), median_cert_gain=float(np.median(cert_g))))
    harmful = [r for r in ok if r["certified"] and r["arms"]["CRB_cert"]["huber_gain_rel"] < 0]
    summ["safety"] = dict(red_flags=flags, n_certified=sum(r["certified"] for r in ok),
                          n_certified_harmful_T=len(harmful), n_units=len(ok))
    verdict["red_flag"] = bool(flags)
    if flags and "E3b-01" in verdict:
        verdict["E3b-01"] = "RED_FLAG"
    sfx = "" if full else f"_{level}"
    (D / f"summary{sfx}.json").write_text(json.dumps(dict(level=level, n_rows=len(rows), n_failed=len(fails),
                                                          failures=[dict(task=r.get("task"), reason=r.get("failure_reason"))
                                                                    for r in fails], skipped=skipped, tables=summ),
                                                     indent=1))
    (D / f"verdict{sfx}.json").write_text(json.dumps(dict(job="E3b-REAL", level=level, verdict=verdict), indent=1))
    print(json.dumps(verdict))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "full")
