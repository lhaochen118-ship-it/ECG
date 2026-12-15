"""Pre-registered analysis for W0-AUDIT. Usage: PYTHONPATH=. python research_v6/results/W0-AUDIT/analysis.py <level>"""
import sys
from pathlib import Path

from research_v6.common.analysis import by, invariant, load, write

D = Path(__file__).resolve().parent


def main(level):
    rows = load(D, level)
    S, V = {}, {}
    for (t,), rs in sorted(by(rows, "test_id").items()):
        S[t] = invariant(rs)
        S[t]["details"] = [{k: v for k, v in r.items() if k not in ("tb",)} for r in rs if t in ("C0-01", "C0-05", "C0-06")]
        V[t] = S[t]["verdict"] if t != "C0-06" else ("PARTIAL_PASS" if S[t]["verdict"] == "PASS" else "FAIL")
    V["W0_GATE"] = "PASS" if all(v in ("PASS", "PARTIAL_PASS") for v in V.values()) else "FAIL"
    write(D, level, S, V)
    return S, V


if __name__ == "__main__":
    print(main(sys.argv[1])[1])
