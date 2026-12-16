"""Pre-registered analysis X1-CORRECTNESS. Usage: python research_v7/results/X1-CORRECTNESS/analysis.py <level>"""
import sys
from pathlib import Path
from research_v7.common.analysis import by, invariant, load, rate_upper, write
from research_v7.common.core import cp_upper
D = Path(__file__).resolve().parent
LIM = 0.025 + 0.01
INV = ("X1-01", "X1-02", "X1-03", "X1-05", "X1-06", "X1-07", "X1-11")


def main(level):
    rows = load(D, level)
    S, V = {}, {}
    for (t,), rs in sorted(by(rows, "test_id").items()):
        if t in INV:
            S[t] = invariant(rs)
            if t == "X1-01":
                S[t]["max_rel_err"] = max(r.get("max_rel_err", 0) for r in rs)
        elif t == "X1-04":
            cells = {}
            for r in rs:
                for c, (k, n) in r["cells"].items():
                    a = cells.setdefault(c, [0, 0])
                    a[0] += k
                    a[1] += n
            S[t] = {c: dict(k=k, n=n, rate=k / n, cp_upper95=cp_upper(k, n), verdict="PASS" if cp_upper(k, n) <= LIM
                            else "FAIL") for c, (k, n) in sorted(cells.items())}
            bad = sum(r["status"] != "ok" for r in rs)
            S[t]["verdict"] = "PASS" if bad == 0 and all(v["verdict"] == "PASS" for v in S[t].values()
                                                         if isinstance(v, dict)) else "FAIL"
        else:
            S[t] = rate_upper(rs, LIM, "n", "k")
            if any("n_fail" in r and r["n_fail"] for r in rs):
                S[t]["verdict"] = "FAIL"
            if t == "X1-08":
                S[t]["harm_sel"] = sum(r.get("harm_sel", 0) for r in rs)
        V[t] = S[t]["verdict"]
    V["GATE_X1"] = "PASS" if len(V) == 11 and all(v == "PASS" for v in V.values()) else "FAIL"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
