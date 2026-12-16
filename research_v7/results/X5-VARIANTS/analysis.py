"""Pre-registered analysis X5-VARIANTS. Usage: python research_v7/results/X5-VARIANTS/analysis.py <level>"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from research_v7.common.analysis import load, write
from research_v7.common.core import cp_lower, cp_upper

D = Path(__file__).resolve().parent
ROOT = D.parents[2]


def harm(s):
    return s["selected"] != "F" and s["gain_T"] < 0


def stats(rs, v):
    rs = [r for r in rs if v in r["sel"]]
    if not rs:
        return None
    dep = sum(r["sel"][v]["selected"] != "F" for r in rs)
    hm = sum(harm(r["sel"][v]) for r in rs)
    cap = [r["sel"][v]["gain_T"] / r["oracle_any"] for r in rs if r["oracle_any"] > 0]
    return dict(n=len(rs), deploy=dep, harm=hm, harm_cp_upper=cp_upper(hm, len(rs)), harm_cp_lower=cp_lower(hm, len(rs)),
                captured=float(np.mean(cap)) if cap else 0.0,
                picks=dict(Counter(f"{r['sel'][v]['selected']}|{r['sel'][v]['clip']}" for r in rs)))


def main(level):
    rows = load(D, level)
    failed = [r.get("unit_id") for r in rows if r["status"] != "ok"]
    ok = [r for r in rows if r["status"] == "ok"]
    real = [r for r in ok if r["kind"] == "real"]
    cov = [r for r in ok if r["kind"] == "cov"]
    grp = defaultdict(list)
    for r in real:
        g = "X4" if r["test_id"] == "X4-01" else r["design"] + ("" if r["design"] != "IID" else "-dev")
        grp[g].append(r)
    grp["regimeA"] = [r for r in real if r["design"] in ("E3b", "IID")]
    variants = sorted({v for r in real for v in r["sel"]})
    S = {"groups": {g: {v: stats(rs, v) for v in variants} for g, rs in grp.items()}}
    # coverage
    C = {}
    for r in cov:
        for k, m in r["miss"].items():
            C[f"{k}|{r['fam']}|{r['n']}"] = dict(k=m, n=r["reps"], cp_lower=cp_lower(m, r["reps"]),
                                                 cp_upper=cp_upper(m, r["reps"]))
    S["coverage"] = C
    bad_cov = {k: v for k, v in C.items() if v["cp_lower"] > .025}
    # sanity vs X3
    x3 = {}
    p = ROOT / "research_v7/results/X3-DEV/raw/full/X3-DEV.jsonl"
    if p.exists():
        for l in open(p):
            q = json.loads(l)
            if q["status"] == "ok":
                x3[q["unit_id"]] = q["cmm"]["betting"]["selected"]
    mism = [r["unit_id"] for r in real if r["test_id"] != "X4-01" and r["unit_id"] in x3
            and x3[r["unit_id"]] != r["sel"]["base_betting"]["selected"]]
    S["sanity_base_vs_X3"] = dict(compared=sum(r["unit_id"] in x3 for r in real if r["test_id"] != "X4-01"),
                                  mismatches=mism)
    base = S["groups"]["regimeA"]["base_betting"]
    V = {}
    for v in variants:
        a = S["groups"]["regimeA"].get(v)
        if v.startswith("probe"):
            e3, b3 = S["groups"]["E3"][v], S["groups"]["E3"]["base_betting"]
            V[v] = ("FAIL" if e3["harm_cp_lower"] > .10 else
                    "POS" if e3["deploy"] >= b3["deploy"] - 1 and e3["harm"] <= b3["harm"] else
                    "MIXED" if e3["deploy"] >= .5 * b3["deploy"] else "MILD_NEG")
            continue
        if v == "base_betting":
            V[v] = "REFERENCE"
            continue
        covkey = {"fh_eb": "fh_eb", "fixseq_fh_eb": "fh_eb", "cv_alloc": "cv_alloc", "cv_beta.5": "cv_beta5"}.get(v)
        covbad = covkey is not None and any(k.startswith(covkey + "|") for k in bad_cov)
        if a["harm_cp_lower"] > .10 or covbad:
            V[v] = "FAIL"
        elif (a["harm_cp_upper"] <= .10 and a["deploy"] >= base["deploy"] + 10
              and a["captured"] >= base["captured"] + .10):
            V[v] = "STRONG_POS"
        elif a["harm_cp_upper"] <= .10 and (a["deploy"] > base["deploy"] or a["captured"] > base["captured"]) and not (
                a["deploy"] < base["deploy"] and a["captured"] < base["captured"]):
            V[v] = "POS" if (a["deploy"] >= base["deploy"] and a["captured"] >= base["captured"]) else "MIXED"
        elif a["harm_cp_upper"] > .10:
            V[v] = "MIXED"
        else:
            V[v] = "MILD_NEG"
    V["coverage_all"] = "PASS" if not bad_cov else "FAIL"
    V["sanity_base_eq_X3"] = "PASS" if not mism else "FAIL"
    V["units"] = "PASS" if not failed else f"FAIL({len(failed)})"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
