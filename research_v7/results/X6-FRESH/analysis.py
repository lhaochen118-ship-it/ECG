"""Pre-registered analysis X6-FRESH. Usage: python research_v7/results/X6-FRESH/analysis.py <level>"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from research_v7.common.analysis import load, write
from research_v7.common.core import cp_lower, cp_upper

D = Path(__file__).resolve().parent
PRIMARY = ("menu_clips", "clip90_betting", "fixseq_clip90")


def harm(s):
    return s["selected"] != "F" and s["gain_T"] < 0


def stats(rs, v):
    rs = [r for r in rs if v in r["sel"]]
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
    variants = sorted({v for r in ok for v in r["sel"]})
    by = defaultdict(list)
    for r in ok:
        by[r["task"]].append(r)
    S = {"all": {v: stats(ok, v) for v in variants},
         "per_task": {t: {v: stats(rs, v) for v in variants} for t, rs in by.items()},
         "oracle_pos": {t: sum(r["oracle_any"] > 0 for r in rs) for t, rs in by.items()},
         "B_over_sd": {t: {c: float(np.median([r["B"][c] / max(r["sd_D"][c], 1e-300) for r in rs]))
                           for c in rs[0]["B"]} for t, rs in by.items()}}
    base = S["all"]["base_betting"]
    V = {}
    for v in variants:
        a = S["all"][v]
        if v == "base_betting":
            V[v] = "REFERENCE"
        elif a["harm_cp_lower"] > .10:
            V[v] = "FAIL"
        elif a["harm_cp_upper"] <= .12 and a["deploy"] >= base["deploy"] + 5 and a["captured"] >= base["captured"] + .10:
            V[v] = "STRONG_POS"
        elif a["harm_cp_upper"] <= .12 and (a["deploy"] > base["deploy"] or a["captured"] > base["captured"]) and not (
                a["deploy"] < base["deploy"] and a["captured"] < base["captured"]):
            V[v] = "POS" if (a["deploy"] >= base["deploy"] and a["captured"] >= base["captured"]) else "MIXED"
        elif a["harm_cp_upper"] > .12:
            V[v] = "MIXED"
        else:
            V[v] = "MILD_NEG"
    for h, v in zip(("H6a", "H6b", "H6c"), PRIMARY):
        V[h] = "CONFIRMED" if V.get(v) in ("STRONG_POS", "POS") else "NOT_CONFIRMED"
    V["units"] = "PASS" if not failed and len(ok) == 40 * (level == "full") + 1 * (level == "smoke") else \
        f"FAIL(failed={len(failed)},ok={len(ok)})"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
