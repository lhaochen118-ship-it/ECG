"""Pre-registered analysis for W3-DEV (written before screening/full results were opened).
Usage: PYTHONPATH=. python research_v6/results/W3-DEV/analysis.py <level>"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from research_v6.common.analysis import load, write
from research_v6.common.core import cp_upper

D = Path(__file__).resolve().parent
ARMS_CMP = ["SABER", "SABER_fixed", "SABER_local_no_cert", "SABER_global_uncert", "S_pointwise", "WLTT", "LTT_global",
            "CRB_global_cert", "CRB_global_uncert", "LGB_retrain_HS", "LGB_retrain_HSV", "LGB_recent_only_S",
            "LGB_recent_only_SV", "LGB_recency_weighted_HS", "LGB_recency_weighted_HSV", "LGB_tuned_HS", "ScoreStop",
            "SABER_Lw0.0", "SABER_Lw0.25", "SABER_Lw0.5", "SABER_Lw1.0"]


def tci(x):
    from scipy.stats import t
    x = np.asarray(x, float)
    if len(x) < 2:
        return [float(x.mean()) if len(x) else None] * 2
    h = t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean() - h), float(x.mean() + h)]


def main(level):
    rows = [r for r in load(D, level)]
    ok = [r for r in rows if r["status"] == "ok"]
    failed = [dict(unit=r.get("unit_id"), error=r.get("error")) for r in rows if r["status"] != "ok"]
    g = defaultdict(list)
    for r in ok:
        g[(r["design"], r["task"])].append(r)
    T = {}
    for (des, task), rs in sorted(g.items()):
        t = dict(n_seeds=len(rs), regime=rs[0]["regime"])
        for a in ARMS_CMP:
            v = [r["arms"][a]["huber_gain"] for r in rs if a in r["arms"]]
            vr = [r["arms"][a]["huber_gain_rel"] for r in rs if a in r["arms"]]
            if v:
                t[a] = dict(mean_gain=float(np.mean(v)), ci95=tci(v), mean_rel=float(np.mean(vr)),
                            n_pos=int(sum(x > 0 for x in v)), n_neg=int(sum(x < 0 for x in v)))
        st = [r["saber"]["0.25"]["state"] for r in rs]
        t["SABER_states"] = {s: st.count(s) for s in set(st)}
        t["SABER_cert_rate"] = st.count("CERTIFIED_IMPROVEMENT") / len(st)
        t["SABER_cert_rate_by_Lw"] = {Lw: float(np.mean([r["saber"][Lw]["state"] == "CERTIFIED_IMPROVEMENT"
                                                          for r in rs])) for Lw in ("0.0", "0.25", "0.5", "1.0")}
        t["SP_cert_rate"] = float(np.mean([bool(r["global_tests"].get("sp")) for r in rs]))
        t["SP_status"] = sorted(set(r["global_tests"].get("sp_status") for r in rs))
        t["WLTT_deploy_rate"] = float(np.mean([r["global_tests"].get("wltt_a", 0) > 0 for r in rs]))
        t["LTT_deploy_rate"] = float(np.mean([r["global_tests"].get("ltt_a", 0) > 0 for r in rs]))
        t["CRB_cert_rate"] = float(np.mean([r["crb_certified"] for r in rs]))
        t["frac_Teval_inactive"] = float(np.mean([r["frac_Teval_inactive"] for r in rs]))
        t["labels_SV"] = float(np.mean([r["labels_used"]["S"] + r["labels_used"]["V"] for r in rs]))
        t["median_runtime_s"] = float(np.median([r["runtime_s"] for r in rs]))
        T[f"{des}|{task}"] = t
    # harmful certified updates (unit level)
    cert_units = [r for r in ok if r["saber"]["0.25"]["state"] == "CERTIFIED_IMPROVEMENT"]
    harm = sum(r["arms"]["SABER"]["huber_gain"] < 0 for r in cert_units)
    inactive_on = sum(any(a != 0 and not act for a, act in zip(r["deployed_scales_primary"], r["active"]))
                      for r in ok)
    audit_ok = all(all(v for k, v in r["audit"].items() if k != "cert_changed_under_yV_mut") for r in ok)
    V = {}
    e3 = [r for r in ok if r["design"] == "E3"]
    e3_harm = sum(r["arms"]["SABER"]["huber_gain"] < 0 for r in e3 if r["saber"]["0.25"]["state"] ==
                  "CERTIFIED_IMPROVEMENT")
    V["R3-01"] = "PASS" if (e3 and inactive_on == 0 and e3_harm == 0) else "FAIL"
    V["R3-02"] = "REPORTED" if any(r["design"] == "E3b" for r in ok) else "NOT_RUN"
    V["R3-03"] = "REPORTED" if any(r["design"] == "IID" for r in ok) else "NOT_RUN"
    temp = [r for r in ok if r["design"] != "IID"]
    V["R3-04"] = "PASS" if temp and all(all(k in r["arms"] for k in ("LGB_recent_only_S", "LGB_recency_weighted_HS",
                                                                      "LGB_recency_weighted_HSV")) for r in temp) \
        else "FAIL"
    V["R3-05"] = "REPORTED"
    V["R3-06"] = "PASS" if audit_ok else "FAIL"
    # ---- W3 gate (spec §11 W3); task result: temporal tasks from E3b (deployment design), others IID
    main_keys = [k for k in T if k.startswith("E3b|") or k.startswith("IID|")]
    pos_tasks = [k for k in main_keys if T[k]["SABER"]["mean_gain"] > 0]
    saber_rate = np.mean([r["saber"]["0.25"]["state"] == "CERTIFIED_IMPROVEMENT" for r in ok]) if ok else 0
    sp_rate = np.mean([bool(r["global_tests"].get("sp")) for r in ok]) if ok else 0
    temporal_win = [k for k in main_keys if k.startswith("E3b|") and
                    T[k]["SABER"]["mean_gain"] > max(T[k]["LGB_retrain_HS"]["mean_gain"],
                                                     T[k]["LGB_recency_weighted_HS"]["mean_gain"],
                                                     T[k]["LGB_recency_weighted_HSV"]["mean_gain"])]
    gate = dict(no_harm_in_support_mismatch=V["R3-01"] == "PASS",
                positive_tasks=len(pos_tasks), positive_tasks_list=pos_tasks, positive_ge_3of8=len(pos_tasks) >= 3,
                saber_cert_rate=float(saber_rate), sp_cert_rate=float(sp_rate),
                better_power_than_SP=bool(saber_rate > sp_rate),
                temporal_win_vs_retrain_and_recency=temporal_win, temporal_win=len(temporal_win) >= 1,
                no_failed_units=not failed)
    V["W3_GATE"] = "PASS" if all(gate[k] for k in ("no_harm_in_support_mismatch", "positive_ge_3of8",
                                                   "better_power_than_SP", "temporal_win", "no_failed_units")) \
        else "FAIL"
    safety = dict(n_certified_units=len(cert_units), harmful=harm,
                  cp_upper95=cp_upper(harm, len(cert_units)) if cert_units else None)
    write(D, level, dict(tasks=T, gate=gate, safety=safety, failed=failed, inactive_bins_patched=inactive_on), V)
    return T, V


if __name__ == "__main__":
    t, v = main(sys.argv[1])
    print(v)
