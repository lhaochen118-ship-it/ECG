"""G0-B analysis — applies the locked rule of protocol.md to raw/{null,power}_*.jsonl.

Outputs null_calibration.csv, power.csv, verdict.json (this directory)."""
from __future__ import annotations

import csv
import glob
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALPHA = 0.05
METHODS = ["row_eproc", "row_boot", "group_boot", "group_eproc", "time_block"]
CLAIMS = {"row_eproc": {"B01", "B07"}, "group_eproc": {"B01", "B02", "B03", "B04", "B05", "B08"}}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def load(phase):
    rows = []
    for f in sorted(glob.glob(str(HERE / "raw" / f"{phase}_s*.jsonl"))):
        rows += [json.loads(l) for l in open(f)]
    return rows


def key(r):
    k = r["design"]
    if r.get("extra", {}).get("max_steps") is not None:
        k += f"_K{r['extra']['max_steps']}"
    return k


def null_table(rows):
    agg = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))   # design -> method -> [n, false, any]
    for r in rows:
        for m in METHODS:
            v = r.get(m)
            if v is None:
                continue
            a = agg[key(r)][m]
            a[0] += 1
            a[1] += int(v["false"])
            a[2] += int(v["consolidated"])
    out = []
    for d in sorted(agg):
        for m in METHODS:
            if m not in agg[d]:
                continue
            n, kf, ka = agg[d][m]
            lo, hi = wilson(kf, n)
            claimed = d.split("_")[0] in CLAIMS.get(m, set())
            out.append(dict(design=d, method=m, reps=n, false_consolidations=kf, rate=kf / n if n else float("nan"),
                            wilson_lo=lo, wilson_hi=hi, any_consolidation_rate=ka / n if n else float("nan"),
                            claimed=claimed,
                            verdict=("PASS" if lo <= ALPHA else "FAIL") if claimed else "NOT_CLAIMED"))
    return out


def power_table(rows):
    agg = defaultdict(lambda: [0, 0, 0, []])
    for r in rows:
        for m in METHODS:
            v = r.get(m)
            if v is None:
                continue
            a = agg[(r["design"], r["delta"], m)]
            a[0] += 1
            a[1] += int(v["consolidated"] and (v["true_gain"] or 0) > 0)
            a[2] += int(v["false"])
            nu = r.get("row_n_used" if m == "row_eproc" else "group_n_used" if m == "group_eproc" else None)
            if v["consolidated"] and nu:
                a[3].append(nu[0])
    out = []
    for (d, delta, m), (n, kt, kf, nu) in sorted(agg.items()):
        lo, hi = wilson(kt, n)
        out.append(dict(design=d, delta=delta, method=m, reps=n, power=kt / n, wilson_lo=lo, wilson_hi=hi,
                        false_rate=kf / n, median_n_used=(sorted(nu)[len(nu) // 2] if nu else None)))
    return out


def write(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main(phase_files=("null", "power")):
    nt = null_table(load("null"))
    write(HERE / "null_calibration.csv", nt)
    pt = power_table(load("power"))
    write(HERE / "power.csv", pt)
    claimed = [r for r in nt if r["claimed"]]
    verdict = dict(G0_B=("PASS" if claimed and all(r["verdict"] == "PASS" for r in claimed) else
                         "FAIL" if claimed else "NO_DATA"),
                   claimed=[{k: r[k] for k in ("design", "method", "reps", "rate", "wilson_lo", "wilson_hi",
                                                "verdict")} for r in claimed],
                   n_null_rows=sum(1 for _ in load("null")), n_power_rows=len(load("power")))
    (HERE / "verdict.json").write_text(json.dumps(verdict, indent=1))
    print(json.dumps(dict(G0_B=verdict["G0_B"], n_null=verdict["n_null_rows"], n_power=verdict["n_power_rows"])))


if __name__ == "__main__":
    main()
