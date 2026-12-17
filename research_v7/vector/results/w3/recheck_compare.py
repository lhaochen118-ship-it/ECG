"""Compare W3 full stored rows with the re-run under the final code (optimizer warm_start=False, eps blocks as constants).
Writes RECHECK_FINAL_CODE.md. usage: python recheck_compare.py"""
import json
from pathlib import Path

D = Path(__file__).resolve().parent


def load(p):
    return {json.loads(l)["unit"]["unit_id"]: json.loads(l)["out"] for l in open(p)}


a, b = load(D / "raw/full/rows.jsonl"), load(D / "raw/recheck_final_code/rows.jsonl")
real = [u for u in a if u.startswith("real")]
dmax, dep_diff, gmax, n_arm = 0.0, [], 0.0, 0
for u in real:
    for grp in ("arms", "w3b_arms"):
        for k, x in a[u][grp].items():
            y = b[u][grp][k]
            n_arm += 1
            dmax = max(dmax, max(abs(p - q) for p, q in zip(x["a"], y["a"])))
            gmax = max(gmax, abs(x["gain_te"] - y["gain_te"]))
            if x["deploy"] != y["deploy"]:
                dep_diff.append((u, k))
semi = [u for u in a if u.startswith("semi")]
semi_same = sum(json.dumps(a[u]["methods"], sort_keys=True) == json.dumps(b[u]["methods"], sort_keys=True) for u in semi)
semi_keys = sorted(a[semi[0]].keys()) if semi else []
L = ["# W3 re-run with the final code (2026-12-17)", "",
     "Re-run of W3 full (same units, seeds and data) after two optimizer changes:",
     "1. ε blocks > 256 rows passed as constant data;",
     "2. `warm_start=False`.", "",
     "Raw: `raw/recheck_final_code/rows.jsonl`. Script: `recheck_compare.py`.", "",
     f"- real units: {len(real)}; arm results compared: {n_arm}",
     f"- max |Δa| over every arm (incl. W3b): {dmax:.2e}",
     f"- max |Δ TE gain|: {gmax:.2e}",
     f"- deploy decisions that differ: {len(dep_diff)} {dep_diff[:10]}",
     f"- semi-synthetic units: {len(semi)}; identical `methods` (all per-rep outcomes): {semi_same}/{len(semi)} (row keys: {semi_keys})", ""]
(D / "RECHECK_FINAL_CODE.md").write_text("\n".join(L))
print("\n".join(L))
