"""Pre-registered analysis X4-CONFIRM. Usage: python research_v7/results/X4-CONFIRM/analysis.py <level>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from research_v7.common.analysis import by, load, write
from research_v7.common.core import cp_upper

D = Path(__file__).resolve().parent


def main(level):
    rows = load(D, level)
    failed = [r.get("unit_id") for r in rows if r["status"] != "ok"]
    ok = [r for r in rows if r["status"] == "ok"]
    S = {}
    for (task,), rs in sorted(by(ok, "task").items()):
        cap = [r["cmm"]["betting"]["gain_T"] / r["oracle_gain_T"] for r in rs if r["oracle_gain_T"] > 0]
        S[task] = dict(n=len(rs), mean_gain_betting=float(np.mean([r["cmm"]["betting"]["gain_T"] for r in rs])),
                       deploy=sum(r["cmm"]["betting"]["selected"] != "F" for r in rs),
                       harm=sum(r["cmm"]["betting"]["selected"] != "F" and r["cmm"]["betting"]["gain_T"] < 0
                                for r in rs),
                       captured=float(np.mean(cap)) if cap else None,
                       oracle_mean=float(np.mean([r["oracle_gain_T"] for r in rs])),
                       picks=dict(Counter(r["cmm"]["betting"]["selected"] for r in rs)),
                       variants={v: dict(deploy=sum(r["cmm"][v]["selected"] != "F" for r in rs),
                                         mean_gain=float(np.mean([r["cmm"][v]["gain_T"] for r in rs])))
                                 for v in ("prpl", "cv", "ttest")},
                       saberx={Lw: sum(r["saberx"][Lw]["deploy"] for r in rs) for Lw in ("0.0", "0.25", "0.5", "1.0")},
                       naive_harm={c: sum(r["cands"][c]["gain_T"] < 0 for r in rs) for c in rs[0]["cands"]})
    k = sum(s["harm"] for s in S.values())
    n = len(ok)
    C1 = dict(k=k, n=n, cp_upper95=cp_upper(k, n) if n else 1.0)
    C1["pass_"] = n > 0 and C1["cp_upper95"] <= .10
    C2 = dict(tasks={t: s["mean_gain_betting"] for t, s in S.items()})
    C2["pass_"] = len(S) == 4 and all(v >= 0 for v in C2["tasks"].values())
    S["_gate"] = dict(C1=C1, C2=C2, failed=failed)
    V = {"X4-C1": "PASS" if C1["pass_"] else "FAIL", "X4-C2": "PASS" if C2["pass_"] else "FAIL",
         "X4-temporal": "NOT_RUN"}
    V["GATE_X4"] = "PASS" if C1["pass_"] and C2["pass_"] and not failed and n == 40 else "FAIL"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
