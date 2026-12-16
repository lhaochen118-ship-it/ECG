"""Pre-registered analysis X0-AUDIT. Usage: python research_v7/results/X0-AUDIT/analysis.py <level>"""
import sys
from pathlib import Path
from research_v7.common.analysis import by, invariant, load, write
D = Path(__file__).resolve().parent


def main(level):
    rows = load(D, level)
    S, V = {}, {}
    for (t,), rs in sorted(by(rows, "test_id").items()):
        S[t] = invariant(rs)
        V[t] = S[t]["verdict"]
    if "X0-04" in V and V["X0-04"] == "PASS":
        V["X0-04"] = "PARTIAL_PASS"
    V["GATE_X0"] = "PASS" if len(V) == 4 and all(v in ("PASS", "PARTIAL_PASS") for v in V.values()) else "FAIL"
    write(D, level, S, V)
    print(V)


if __name__ == "__main__":
    main(sys.argv[1])
