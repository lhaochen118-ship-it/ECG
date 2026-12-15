"""Pre-registered analysis for S2-REAL (written before the run). Usage: python analysis.py [smoke|screening|full]"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import beta

D = Path(__file__).parent
HOLD = ("diamonds_carat", "california_income")


def cp_upper(k, n, a=.05):
    return 1.0 if k >= n else float(beta.ppf(1 - a, k + 1, n - k))


def med(v):
    v = [x for x in v if x is not None]
    return float(np.median(v)) if v else None


def main(level="full"):
    rows = [json.loads(l) for p in sorted((D / "raw" / level).glob("*.jsonl")) for l in open(p)]
    fails = [r for r in rows if r.get("status") != "ok"]
    ok = [r for r in rows if r.get("status") == "ok"]
    by = defaultdict(list)
    for r in ok:
        by[r["pair"]].append(r)
    tab = {}
    for p, rs in sorted(by.items()):
        pat = [r for r in rs if r["decision"] != "NO_PATCH_FROM_S"]
        tab[p] = dict(
            n=len(rs), plausibility=rs[0]["plausibility"], decisions=dict(Counter(r["decision"] for r in rs)),
            robust_cert_rate=float(np.mean([r["robust_cert"] for r in rs])),
            unweighted_cert_rate=float(np.mean([r["unweighted_cert"] for r in pat])) if pat else None,
            plugin_cert_rate=float(np.mean([r["plugin_cert"] for r in pat if r["plugin_cert"] is not None]))
            if any(r["plugin_cert"] is not None for r in pat) else None,
            oracle_cert_rate=float(np.mean([r["oracle_cert"] for r in pat if r["oracle_cert"] is not None]))
            if any(r["oracle_cert"] is not None for r in pat) else None,
            coverage=[r.get("covered") for r in pat if "covered" in r],
            median_w_max=med([r.get("w_max") for r in pat]),
            median_target_gain_rel=med([r.get("target_gain_rel") for r in pat]),
            median_source_V_gain_rel=med([r.get("source_V_gain_rel") for r in pat]),
            false_cert_T=sum(r.get("false_cert_T", False) for r in rs),
            unweighted_false_cert_T=sum(bool(r["unweighted_cert"]) and r["target_gain_norm"] <= 0 for r in pat),
            median_runtime_s=med([r["runtime_s"] for r in rs]))
    hold = [r for r in ok if r["pair"] in HOLD]
    k = sum(r.get("false_cert_T", False) for r in hold)
    flag = bool(hold) and cp_upper(k, len(hold)) > .06 and k > 0
    cov = [r["covered"] for r in hold if "covered" in r]
    summ = dict(job="S2-REAL", level=level, n_rows=len(rows), n_failed=len(fails), pairs=tab,
                hold_units=len(hold), hold_false_cert_T=k,
                hold_false_cert_cp_upper=cp_upper(k, len(hold)) if hold else None,
                hold_coverage=f"{sum(cov)}/{len(cov)}")
    verdict = dict(job="S2-REAL", level=level, verdict="REPORTED", safety_flag=flag, failures=len(fails),
                   note="registry S2-01: coverage diagnostics, finite W_max, target scored after certificate")
    sfx = "" if level == "full" else "_" + level
    json.dump(summ, open(D / f"summary{sfx}.json", "w"), indent=1)
    json.dump(verdict, open(D / f"verdict{sfx}.json", "w"), indent=1)
    print(json.dumps(verdict))


if __name__ == "__main__":
    main(*sys.argv[1:])
