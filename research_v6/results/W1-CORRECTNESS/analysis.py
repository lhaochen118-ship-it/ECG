"""Pre-registered analysis for W1-CORRECTNESS (written before screening/full results were opened).
Usage: python research_v6/results/W1-CORRECTNESS/analysis.py <level>"""
import sys
from pathlib import Path

from research_v6.common.analysis import by, invariant, load, rate_upper, write

D = Path(__file__).resolve().parent
ALPHA, DELTA = 0.025, 0.025
RATE = {"A0-09": ALPHA + .01, "A0-12": ALPHA + .01, "A0-14": DELTA + .01, "A0-17": ALPHA + .01}


def main(level):
    rows = load(D, level)
    g = by(rows, "test_id")
    summ, verd = {}, {}
    for (tid,), rs in sorted(g.items()):
        if tid == "A0-09":
            per = {f"design{d}": rate_upper(r, RATE[tid]) for (d,), r in by(rs, "design").items()}
            summ[tid] = per
            verd[tid] = "PASS" if all(v["verdict"] == "PASS" for v in per.values()) else "FAIL"
        elif tid in RATE:
            summ[tid] = rate_upper(rs, RATE[tid])
            verd[tid] = summ[tid]["verdict"]
        else:
            summ[tid] = invariant(rs)
            verd[tid] = summ[tid]["verdict"]
    verd["W1_GATE"] = "PASS" if all(v == "PASS" for k, v in verd.items()) and len(g) == 20 else "FAIL"
    write(D, level, summ, verd)
    return summ, verd


if __name__ == "__main__":
    s, v = main(sys.argv[1])
    print(sum(x == "PASS" for x in v.values()), "PASS /", len(v))
