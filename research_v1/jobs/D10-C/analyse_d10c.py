"""D10-C analysis per protocol.md -> D10C_TABLES.md, verdict.json"""
import json, collections
from pathlib import Path
import numpy as np
H = Path(__file__).parent


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, c - h), min(1, c + h)


NULL = ["C01_t3", "C02_zipf", "C03_rslope", "C04_dup_imb", "R_medicare", "R_avocado", "R_mip"]
METH = ["M1_unit_eproc", "B1_unitsplit_row_eproc", "B0_row_eproc", "B2_cluster_boot"]
R = [json.loads(l) for l in open(H / "raw/full.jsonl")]
by = collections.defaultdict(list)
for r in R: by[r["design"]].append(r)
L = ["# D10-C tables\n", "## False consolidation (Wilson 95 %) and consolidation rate per method\n",
     "| design | ok | failures | " + " | ".join(METH) + " |", "|---" * (len(METH) + 3) + "|"]
res, fail = {}, {}
for dname in NULL + ["C05_N05_1to50", "Y_medicare", "Y_avocado", "Y_mip"]:
    rs = by.get(dname, []); ok = [r for r in rs if r["status"] == "ROW"]; fail[dname] = (len(rs) - len(ok), len(rs))
    cells = []
    for m in METH:
        k = sum(r[m]["false"] for r in ok); con = sum(r[m]["consolidated"] for r in ok); lo, hi = wilson(k, len(ok))
        res[(dname, m)] = (k, len(ok), lo, hi)
        cells.append(f"{k}/{len(ok)} [{lo:.4f}, {hi:.4f}] cons {con / max(len(ok), 1):.3f}")
    L.append(f"| {dname} | {len(ok)} | {fail[dname][0]} | " + " | ".join(cells) + " |")
ok_null = {d: res[(d, "M1_unit_eproc")][3] <= .05 and fail[d][0] <= .01 * max(fail[d][1], 1) and fail[d][1] > 0 for d in NULL}
ok_c05 = bool(fail["C05_N05_1to50"][0] == 0 and fail["C05_N05_1to50"][1] > 0 and res[("C05_N05_1to50", "M1_unit_eproc")][3] <= .05)
verdict = "CONFIRMED" if all(ok_null.values()) and ok_c05 else "NOT CONFIRMED"
L += ["", f"Null designs passing (M1 upper ≤ 0.05, failures ≤ 1 %): {ok_null}", f"C05 alignment (0 failures, upper ≤ 0.05): {ok_c05}",
      f"**Verdict: {verdict}**"]
(H / "D10C_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(verdict=verdict, null=ok_null, c05=ok_c05, failures={k: v[0] for k, v in fail.items()}), open(H / "verdict.json", "w"), indent=1, default=bool)
print("\n".join(L))
