"""D10-S analysis per protocol.md -> D10_TABLES.md, verdict.json"""
import json, collections
from pathlib import Path
import numpy as np
H = Path(__file__).parent
def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, c - h), min(1, c + h)
CLAIMS = {"N01", "N02", "N03_icc0.1", "N03_icc0.3", "N03_icc0.6", "N04", "N05_1to10", "N05_1to50"}
METH = ["M1_unit_eproc", "B1_unitsplit_row_eproc", "B0_row_eproc", "B2_cluster_boot", "C1_row_boot"]
R = [json.loads(l) for l in open(H / "raw/null_s0of1.jsonl")]
by = collections.defaultdict(list)
for r in R: by[r["case"]].append(r)
L = ["# D10-S tables\n", "## Null: false-consolidation rate (completed units), Wilson 95 %\n",
     "| case | n ok | failures | " + " | ".join(METH) + " |", "|---" * (len(METH) + 3) + "|"]
res = {}
for c in sorted(by):
    ok = [r for r in by[c] if r.get("status", "ROW") != "IMPLEMENTATION_FAILURE"]; nf = len(by[c]) - len(ok)
    cells = []
    for m in METH:
        v = [r[m]["false"] for r in ok if isinstance(r.get(m), dict)]
        if not v: cells.append("—"); continue
        k = int(sum(v)); lo, hi = wilson(k, len(v)); res[(c, m)] = (k, len(v), lo, hi)
        cells.append(f"{k/len(v):.4f} [{lo:.4f}, {hi:.4f}]")
    L.append(f"| {c}{' *' if c in CLAIMS else ''} | {len(ok)} | {nf} ({100*nf/len(by[c]):.1f} %) | " + " | ".join(cells) + " |")
L.append("\n\\* claimed design for M1 (independent units).")
# power
P = [json.loads(l) for l in open(H / "raw/power_s0of1.jsonl")]
pb = collections.defaultdict(list)
for r in P: pb[(r["delta"], r["G"])].append(r)
PM = ["M1_unit_eproc", "B0_row_eproc", "B2_cluster_boot", "C1_row_boot"]
L += ["\n## Statistic-level power / counterexample (ICC 0.3, m = 10; rejection rate, 2,000 reps; δ = 0 is the null)\n",
      "| δ | G | " + " | ".join(PM) + " |", "|---" * (len(PM) + 2) + "|"]
for (d, G), rr in sorted(pb.items()):
    L.append(f"| {d} | {G} | " + " | ".join(f"{np.mean([r[m] for r in rr]):.4f}" for m in PM) + " |")
# gate
claimed_ok = all(res[(c, "M1_unit_eproc")][2] <= .05 for c in CLAIMS if (c, "M1_unit_eproc") in res)
fail_cases = [c for c in CLAIMS if (sum(r.get("status") == "IMPLEMENTATION_FAILURE" for r in by[c]) / len(by[c])) > .01]
null0 = {G: np.mean([r["M1_unit_eproc"] for r in pb[(0.0, G)]]) for G in (20, 50, 100, 200)}
null_ok = all(wilson(int(v * 2000), 2000)[0] <= .05 for v in null0.values())
maxhi = max(res[(c, "M1_unit_eproc")][3] for c in CLAIMS)
verdict = "PASS" if claimed_ok and null_ok else "FAIL"
L += [f"\nClaimed designs: M1 Wilson lower bound ≤ 0.05 in all: {claimed_ok} (largest upper bound {maxhi:.4f}).",
      f"Statistic-level δ = 0 M1 rejection rates: { {k: round(v, 4) for k, v in null0.items()} } (compatible with ≤ 0.05: {null_ok}).",
      f"Partially failed claimed cases (> 1 % implementation failures): {fail_cases} — cannot support PASS by themselves.",
      f"**Verdict: {verdict}**"]
(H / "D10_TABLES.md").write_text("\n".join(L) + "\n")
json.dump({"verdict": verdict, "claimed_ok": claimed_ok, "null_stat_ok": null_ok, "partial_fail_cases": fail_cases,
           "max_upper": maxhi}, open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
