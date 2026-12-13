"""D04-C analysis per protocol.md -> D04C_TABLES.md, verdict.json"""
import json, collections
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
ARMS = ["M1-ms", "M1-oracleB", "B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]; NONOR = ["B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]
R = [json.loads(l) for l in open(H / "raw/synth.jsonl")]
fails = [r for r in R if r["status"] != "ROW"]; R = [r for r in R if r["status"] == "ROW"]
c = collections.defaultdict(dict)
for r in R: c[(r["gen"], r["n"], r["arm"])][r["seed"]] = r
GENS = sorted({r["gen"] for r in R}); NS = sorted({r["n"] for r in R})
mv = lambda g, n, a, k: float(np.mean([x[k] for x in c[(g, n, a)].values() if x.get(k) is not None])) if c[(g, n, a)] else np.nan
q = stats.t.ppf(1 - 0.05 / 16, 9)
out = ["# D04-C tables\n", f"Synthetic rows {len(R)}; implementation failures {len(fails)} {sorted({tuple(f['unit'][1:3]) + (f['unit'][4],) for f in fails})}", "",
       "| gen | n | " + " | ".join(ARMS) + " | best comparator | Δ mean [Bonf. lower] | capture M1-ms | pass |", "|---" * (len(ARMS) + 7) + "|"]
cells = {}
for g in GENS:
    for n in NS:
        comps = {a: mv(g, n, a, "risk") for a in NONOR}; bc = min(comps, key=comps.get)
        s = sorted(set(c[(g, n, "M1-ms")]) & set(c[(g, n, bc)]))
        d = np.array([c[(g, n, bc)][i]["risk"] - c[(g, n, "M1-ms")][i]["risk"] for i in s])
        lo = d.mean() - stats.t.ppf(1 - 0.05 / 16, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else np.nan
        cap = mv(g, n, "M1-ms", "capture")
        ok = bool(mv(g, n, "M1-ms", "risk") < comps[bc] and lo > 0 and cap >= .9)
        cells[(g, n)] = ok
        out.append(f"| {g} | {n} | " + " | ".join(f"{mv(g, n, a, 'risk'):.4g}" + ("" if np.isnan(mv(g, n, a, 'capture')) else f" ({mv(g, n, a, 'capture'):.3f})") for a in ARMS)
                   + f" | {bc} | {d.mean():.4g} [{lo:.4g}] (k={len(d)}) | {cap:.3f} | {ok} |")
npass = sum(cells.values()); gens_ok = all(any(v for (g, n), v in cells.items() if g == G) for G in GENS)
verdict = "CONFIRMED" if npass >= 6 and gens_ok else ("PARTIALLY CONFIRMED" if npass >= 3 else "NOT CONFIRMED")
out += ["", "Cells: risk (capture). Pass = lowest risk, paired Bonferroni (8 cells) lower bound > 0 vs best comparator, capture ≥ 0.9.",
        f"Cells passing: {npass}/8; every generator ≥ 1: {gens_ok}. **Verdict: {verdict}**"]
rp = H / "raw/real.jsonl"
if rp.exists():
    RR = [json.loads(l) for l in open(rp)]
    rc = collections.defaultdict(list)
    for r in RR:
        if r["status"] == "ROW": rc[(r["slug"], r["arm"])].append(r["metrics"].get("rmse"))
    out += ["\n## Real (descriptive, confirmation partition): mean RMSE over registered reps\n", "| task | M1-ms | B1 | B2 | B3 |", "|---|---|---|---|---|"]
    for t in sorted({k[0] for k in rc}):
        out.append(f"| {t} | " + " | ".join(f"{np.mean(rc[(t, a)]):.4g} (k={len(rc[(t, a)])})" if rc[(t, a)] else "—" for a in ["M1-ms", "B1", "B2", "B3"]) + " |")
    out.append(f"Real failures: {sum(r['status'] != 'ROW' for r in RR)}")
(H / "D04C_TABLES.md").write_text("\n".join(out) + "\n")
json.dump(dict(verdict=verdict, cells={f"{g}_{n}": v for (g, n), v in cells.items()}, failures=len(fails)), open(H / "verdict.json", "w"), indent=1)
print("\n".join(out))
