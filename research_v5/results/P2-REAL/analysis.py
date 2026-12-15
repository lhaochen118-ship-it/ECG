"""Pre-registered analysis for P2-REAL (written before the run). Usage: python analysis.py [smoke|screening|full]"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import beta

D = Path(__file__).parent


def cp_upper(k, n, a=.05):
    return 1.0 if k >= n else float(beta.ppf(1 - a, k + 1, n - k))


def main(level="full"):
    rows = [json.loads(l) for p in sorted((D / "raw" / level).glob("*.jsonl")) for l in open(p)]
    fails = [r for r in rows if r.get("status") != "ok"]
    ok = [r for r in rows if r.get("status") == "ok"]
    by = defaultdict(list)
    for r in ok:
        by[r["task"]].append(r)
    tab = {}
    for t, rs in sorted(by.items()):
        pat = [r for r in rs if r["decision"] != "NO_PATCH_FROM_S"]
        acc = [r for r in rs if r["accept"]]
        tab[t] = dict(
            n=len(rs), decisions=dict(Counter(r["decision"] for r in rs)),
            accept_rate=len(acc) / len(rs),
            median_T_global_gain_rel=float(np.median([r["T_global_gain_rel"] for r in pat])) if pat else None,
            median_T_worst_group_gain_norm=float(np.median([r["T_worst_group_gain_norm"] for r in pat])) if pat else None,
            false_safe_T=sum(r["false_safe_T"] for r in acc),
            median_labels_global=float(np.median([r["n_global_used"] for r in pat])) if pat else None,
            median_labels_group=float(np.median([sum(r["group_used"]) for r in pat if r["group_used"]])) if any(
                r["group_used"] for r in pat) else None,
            abstain_groups=dict(Counter(g for r in pat for g in r["abstain_groups"])),
            median_runtime_s=float(np.median([r["runtime_s"] for r in rs])))
    acc = [r for r in ok if r["accept"]]
    k = sum(r["false_safe_T"] for r in acc)
    flag = bool(acc) and k / len(acc) > .05 and cp_upper(k, len(acc)) > .06
    summ = dict(job="P2-REAL", level=level, n_rows=len(rows), n_failed=len(fails), tasks=tab,
                n_accept=len(acc), false_safe_T=k, false_safe_cp_upper=cp_upper(k, len(acc)) if acc else None)
    verdict = dict(job="P2-REAL", level=level, verdict="REPORTED", safety_flag=flag,
                   failures=len(fails), note="registry P2-01: report abstention and label cost; no pass/fail gate")
    sfx = "" if level == "full" else "_" + level
    json.dump(summ, open(D / f"summary{sfx}.json", "w"), indent=1)
    json.dump(verdict, open(D / f"verdict{sfx}.json", "w"), indent=1)
    print(json.dumps(verdict))


if __name__ == "__main__":
    main(*sys.argv[1:])
