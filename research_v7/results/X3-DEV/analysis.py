"""Pre-registered analysis X3-DEV. Usage: python research_v7/results/X3-DEV/analysis.py <level>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from research_v7.common.analysis import by, load, write
from research_v7.common.core import cp_upper

D = Path(__file__).resolve().parent
VARS = ("betting", "prpl", "cv", "ttest", "probe")


def harm(r, v):
    c = r["cmm"].get(v)
    return c is not None and c["selected"] != "F" and c["gain_T"] < 0


def main(level):
    rows = load(D, level)
    failed = [r.get("unit_id") for r in rows if r["status"] != "ok"]
    ok = [r for r in rows if r["status"] == "ok"]
    S = {}
    for (des, task), rs in sorted(by(ok, "design", "task").items()):
        s = dict(n=len(rs), oracle_mean=float(np.mean([r["oracle_gain_T"] for r in rs])))
        s["saberx"] = {Lw: dict(cert=sum(r["saberx"][Lw]["deploy"] for r in rs),
                                mean_gain=float(np.mean([r["saberx"][Lw]["gain_T"] for r in rs])),
                                harm=sum(r["saberx"][Lw]["deploy"] and r["saberx"][Lw]["gain_T"] < 0 for r in rs))
                       for Lw in ("0.0", "0.25", "0.5", "1.0")}
        s["v6_cert"] = sum(r["saber_v6_state"] == "CERTIFIED_IMPROVEMENT" for r in rs)
        s["gamma_star"] = dict(Counter(str(r["gamma_star"]) for r in rs))
        s["cmm"] = {}
        for v in VARS:
            if v in rs[0]["cmm"]:
                s["cmm"][v] = dict(deploy=sum(r["cmm"][v]["selected"] != "F" for r in rs),
                                   harm=sum(harm(r, v) for r in rs),
                                   mean_gain=float(np.mean([r["cmm"][v]["gain_T"] for r in rs])),
                                   picks=dict(Counter(r["cmm"][v]["selected"] for r in rs)))
        s["naive"] = {c: dict(harm=sum(r["cands"][c]["gain_T"] < 0 for r in rs),
                              mean_gain=float(np.mean([r["cands"][c]["gain_T"] for r in rs])),
                              mean_gain_unclipped=float(np.mean([r["cands"][c]["gain_T_unclipped"] for r in rs])),
                              cv_var_ratio_median=float(np.median([r["cands"][c].get("var_ratio_cv", np.nan)
                                                                   for r in rs])))
                      for c in rs[0]["cands"]}
        cap = [r["cmm"]["betting"]["gain_T"] / r["oracle_gain_T"] for r in rs if r["oracle_gain_T"] > 0]
        s["captured_betting_mean"] = float(np.mean(cap)) if cap else None
        S[f"{des}|{task}"] = s
    regA = [r for r in ok if r["design"] in ("E3b", "IID")]
    k = sum(harm(r, "betting") for r in regA)
    Ga = dict(k=k, n=len(regA), cp_upper95=cp_upper(k, len(regA)) if regA else 1.0)
    Ga["pass_"] = bool(regA) and Ga["cp_upper95"] <= .10
    cap = [r["cmm"]["betting"]["gain_T"] / r["oracle_gain_T"] for r in ok if r["design"] == "E3b"
           and r["oracle_gain_T"] > 0]
    Gb = dict(mean=float(np.mean(cap)) if cap else None, n=len(cap), pass_=bool(cap) and float(np.mean(cap)) >= .5)
    cc = {t: sum(r["saberx"]["0.25"]["deploy"] for r in ok if r["design"] == "E3b" and r["task"] == t)
          for t in ("bike_sharing_dc", "wind_ireland")}
    Gc = dict(cert=cc, pass_=all(v >= 8 for v in cc.values()))
    Gd = dict(failed=failed, n_ok=len(ok), pass_=not failed and len(ok) == 100)
    S["_gate"] = dict(a=Ga, b=Gb, c=Gc, d=Gd)
    V = {"X3-a_harm_regimeA": "PASS" if Ga["pass_"] else "FAIL", "X3-b_captured_E3b": "PASS" if Gb["pass_"] else "FAIL",
         "X3-c_P-X2": "PASS" if Gc["pass_"] else "FAIL", "X3-d_units": "PASS" if Gd["pass_"] else "FAIL",
         "P-X3_IID": "REPORTED", "E1_prpl_ttest": "REPORTED", "E2_cv": "REPORTED", "E3_probe": "REPORTED"}
    V["GATE_X3"] = "PASS" if all(g["pass_"] for g in (Ga, Gb, Gc, Gd)) else "FAIL"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
