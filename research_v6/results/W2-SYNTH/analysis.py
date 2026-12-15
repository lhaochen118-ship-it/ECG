"""Pre-registered analysis for W2-SYNTH (written before screening/full results were opened).
Usage: PYTHONPATH=. python research_v6/results/W2-SYNTH/analysis.py <level>"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from research_v6.common.analysis import load, write
from research_v6.common.core import cp_lower, cp_upper

D = Path(__file__).resolve().parent
ALPHA, DELTA = 0.025, 0.025
FC = ALPHA + DELTA + .01          # false-certificate limit (CP upper)
CSL, QL = ALPHA + .01, DELTA + .01
MODERATE = [("S1-03", "ratio17_alt_n2000"), ("S1-09", "onebin_n2000"), ("S1-10", "mixed_n2000"),
            ("S1-18", "J4_alt")]
NULLS = {"S1-01": None, "S1-02": None, "S1-03": "nullB", "S1-04": "tiltnull", "S1-12": "nullB",
         "S1-16": "nullB", "S1-20": None}


def rate(reps, key, cond=None):
    rs = [r for r in reps if key in r and (cond is None or cond(r))]
    k = sum(bool(r[key]) for r in rs)
    return dict(n=len(rs), k=k, rate=k / len(rs) if rs else None, cp_upper95=cp_upper(k, len(rs)),
                cp_lower95=cp_lower(k, len(rs)))


def med(v):
    v = [np.inf if x is None else x for x in v]
    return float(np.median(v)) if v else None


def main(level):
    rows = load(D, level)
    failed = [r for r in rows if r["status"] != "ok"]
    des = defaultdict(list)
    for r in rows:
        if r["status"] == "ok":
            des[(r["test_id"], r["design_id"])] += r["reps"]
    S = {}
    for (t, d), reps in sorted(des.items()):
        s = dict(reps=len(reps))
        if t == "S1-16":
            for mo in ("uniform", "rr", "adaptive"):
                s[mo] = dict(cert=rate(reps, f"{mo}_cert"), false=rate(reps, f"{mo}_false_cert"),
                             median_ltc=med([r[f"{mo}_ltc"] for r in reps]))
        elif t == "S1-17":
            s["ever_cert"] = rate(reps, "ever_cert")
        else:
            for k in ("cert", "false_cert", "cs_cover", "q_cover", "tr_cover", "lcb_viol", "sel_cover",
                      "harmful_sel", "oracle_cert", "a_inactive_nonzero", "sp_cert", "sp_false", "wltt_cert",
                      "wltt_false", "wlttgrid_cert", "wlttgrid_false", "fixed_cert", "fixed_false", "v5_cert",
                      "eb_cert", "naive_any_miss", "naive_false_cert"):
                if any(k in r for r in reps):
                    s[k] = rate(reps, k)
            s["lcb_viol_on_cover"] = rate(reps, "lcb_viol", lambda r: r.get("cs_cover") and r.get("q_cover")
                                          and r.get("tr_cover"))
            s["states"] = {st: sum(r["state"] == st for r in reps) for st in
                           ("CERTIFIED_IMPROVEMENT", "CERTIFIED_NONINFERIOR", "NO_UPDATE", "ABSTAIN")}
            s["mean_truth_dep"] = float(np.mean([r["truth_dep"] for r in reps]))
            s["median_runtime_s"] = float(np.median([r["rt"] for r in reps]))
            if "global_naive_gain" in reps[0]:
                s["global_patch_true_gain"] = reps[0]["global_naive_gain"]
            if t == "S1-14":
                s["median_ltc_saber"] = med([r["ltc_saber"] for r in reps])
                s["median_ltc_sp"] = med([r["ltc_sp"] for r in reps])
            if any("a" in r for r in reps):
                A = np.array([r["a"] for r in reps if "a" in r])
                s["mean_scale_by_bin"] = A.mean(0).tolist()
        S[f"{t}|{d}"] = s

    def ds(t):
        return {k.split("|")[1]: v for k, v in S.items() if k.startswith(t + "|")}

    def fc_ok(v, key="false_cert"):
        return v[key]["cp_upper95"] <= FC

    def cov_ok(v):
        return (1 - v["cs_cover"]["cp_lower95"] if False else cp_upper(v["cs_cover"]["n"] - v["cs_cover"]["k"],
                v["cs_cover"]["n"])) <= CSL

    def q_ok(v):
        return cp_upper(v["q_cover"]["n"] - v["q_cover"]["k"], v["q_cover"]["n"]) <= QL

    V = {}
    V["S1-01"] = all(fc_ok(v) for v in ds("S1-01").values())
    V["S1-02"] = all(fc_ok(v) and cov_ok(v) for v in ds("S1-02").values())
    d3 = ds("S1-03")
    V["S1-03"] = (fc_ok(d3["ratio17_nullB_n2000"]) and all(cov_ok(v) for v in d3.values())
                  and d3["ratio17_alt_n2000"]["cert"]["rate"] >= d3["ratio17_alt_n2000"]["sp_cert"]["rate"])
    V["S1-04"] = all(fc_ok(v) for k, v in ds("S1-04").items() if k.startswith("tiltnull"))
    V["S1-05"] = "REPORTED"
    V["S1-06"] = "REPORTED"
    V["S1-07"] = all(v["a_inactive_nonzero"]["k"] == 0 and fc_ok(v) for v in ds("S1-07").values())
    V["S1-08"] = all(q_ok(v) and fc_ok(v) for v in ds("S1-08").values())
    d9 = ds("S1-09")
    V["S1-09"] = d9["onebin_n2000"]["cert"]["rate"] >= .80 and all(fc_ok(v) for v in d9.values())
    V["S1-10"] = all(v["harmful_sel"]["cp_upper95"] <= CSL and fc_ok(v) for v in ds("S1-10").values())
    V["S1-11"] = "REPORTED"
    V["S1-12"] = all(fc_ok(v) for k, v in ds("S1-12").items() if "nullB" in k)
    V["S1-13"] = all(cp_upper(v["sel_cover"]["n"] - v["sel_cover"]["k"], v["sel_cover"]["n"]) <= CSL
                     for v in ds("S1-13").values())
    d14 = ds("S1-14")
    ok14 = []
    for lab in ("hinoiseA", "hinoiseB"):
        v = d14[f"{lab}_n2000"]
        gain = v["cert"]["rate"] - v["sp_cert"]["rate"]
        ls, lp = v["median_ltc_saber"], v["median_ltc_sp"]
        red = (1 - ls / lp) if np.isfinite(lp) and lp > 0 else (1.0 if np.isfinite(ls) else 0.0)
        ok14.append(gain >= .20 or red >= .30)
    V["S1-14"] = all(ok14)
    V["S1-15"] = all(v["lcb_viol_on_cover"]["k"] == 0 for v in ds("S1-15").values())
    d16 = ds("S1-16")
    V["S1-16"] = d16["adapt_nullB"]["adaptive"]["false"]["cp_upper95"] <= FC
    V["S1-17"] = all(v["ever_cert"]["cp_upper95"] <= FC for v in ds("S1-17").values())
    V["S1-18"] = all(cov_ok(v) for v in ds("S1-18").values())
    V["S1-19"] = all(v["cert"]["k"] == 0 for v in ds("S1-19").values())
    d20 = ds("S1-20")["J8_nullB"]
    V["S1-20"] = cov_ok(d20) and fc_ok(d20)
    V = {k: ("PASS" if v is True else "FAIL" if v is False else v) for k, v in V.items()}
    # ---- W2 gate (spec §11 W2)
    null_designs = [v for k, v in S.items() if ("null" in k.split("|")[1] or k.startswith(("S1-01", "S1-02")))
                    and "false_cert" in v]
    g = dict(
        false_cert_all_nulls=all(fc_ok(v) for v in null_designs),
        mass_coverage_all=all(q_ok(v) for v in S.values() if "q_cover" in v),
        cs_coverage_all=all(cov_ok(v) for v in S.values() if "cs_cover" in v),
        power80_in_3of4_moderate=sum(S[f"{t}|{d}"]["cert"]["rate"] >= .8 for t, d in MODERATE) >= 3,
        s1_14_vs_pointwise=V["S1-14"] == "PASS",
        support_off_no_false_cert=all(v["false_cert"]["k"] == 0 for v in ds("S1-07").values()),
        no_failed_units=len(failed) == 0)
    V["W2_GATE"] = "PASS" if all(g.values()) else "FAIL"
    write(D, level, dict(designs=S, gate=g, failed_units=len(failed)), V)
    return S, V


if __name__ == "__main__":
    s, v = main(sys.argv[1])
    print({k: x for k, x in v.items()})
