"""D04-D analysis per protocol.md -> D04D_TABLES.md, verdict.json. Usage: analyse_d04d.py [full.jsonl]"""
import json, sys, collections
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else str(H / "raw/full.jsonl")
ARMS = ["M1", "M1-ms", "M1-oracleB", "B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]
SUB = ["B3", "SIR", "SAVE", "MLP-OPG"]; NONOR = ["B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]
R = [json.loads(l) for l in open(SRC)]
fails = [r for r in R if r.get("status") != "ROW"]; R = [r for r in R if r.get("status") == "ROW"]
c = collections.defaultdict(dict)
for r in R: c[(r["gen"], r["n"], r["arm"])][r["seed"]] = r
GENS = sorted({r["gen"] for r in R}); NS = sorted({r["n"] for r in R})


def mv(g, n, a, k):
    v = [x[k] for x in c[(g, n, a)].values() if x.get(k) is not None]
    return (float(np.mean(v)), float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, len(v)) if v else (np.nan, np.nan, 0)


def n90(g, a):
    for n in NS:
        m = mv(g, n, a, "capture")[0]
        if m == m and m >= .9: return n
    return np.inf


out = ["# D04-D tables\n", f"Rows {len(R)}; implementation failures {len(fails)} {sorted({(f['unit'][0], f['unit'][3]) for f in fails if 'unit' in f})}", ""]
for g in GENS:
    out += [f"## {g}: mean capture (sd) / mean test MSE over seeds\n", "| n | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
    for n in NS:
        cells = []
        for a in ARMS:
            cm, cs, _ = mv(g, n, a, "capture"); rm, _, k = mv(g, n, a, "risk")
            cells.append(("—" if cm != cm else f"{cm:.3f} ({cs:.2f})") + f" / {rm:.3g}" + ("" if k == 5 else f" [k={k}]"))
        out.append(f"| {n} | " + " | ".join(cells) + " |")
    out.append("| n90 | " + " | ".join(str(n90(g, a)) for a in ARMS) + " |\n")
# gate (a)
ga = {}
for g in GENS:
    mbest = min(n90(g, "M1"), n90(g, "M1-ms")); bbest = min(n90(g, a) for a in SUB)
    ga[g] = bool(np.isfinite(mbest) and mbest <= bbest)
pa = sum(ga.values()) >= 3
# gate (b)
gb = {}
for M in ("M1", "M1-ms"):
    ok = True; det = []
    for g in ("G01", "G05"):
        for n in [n for n in NS if n >= 4096]:
            rm = mv(g, n, M, "risk")[0]; comps = {a: mv(g, n, a, "risk")[0] for a in NONOR}
            bc = min(comps, key=comps.get)
            if not rm < comps[bc]: ok = False; det.append((g, n, "not lowest", bc)); continue
            s = sorted(set(c[(g, n, M)]) & set(c[(g, n, bc)]))
            d = np.array([c[(g, n, bc)][i]["risk"] - c[(g, n, M)][i]["risk"] for i in s])
            lo = d.mean() - stats.t.ppf(.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
            det.append((g, n, bc, round(float(d.mean()), 4), round(float(lo), 4)))
            if lo <= 0: ok = False
    gb[M] = (ok and len(det) == 4, det)
pb = any(v[0] for v in gb.values())
# fail rule
fl = {}
for g in GENS:
    mn = min(n90(g, "M1"), n90(g, "M1-ms")); mr = min(mv(g, NS[-1], "M1", "risk")[0], mv(g, NS[-1], "M1-ms", "risk")[0])
    fl[g] = [a for a in SUB if n90(g, a) <= mn and mv(g, NS[-1], a, "risk")[0] <= mr]
nf = sum(bool(v) for v in fl.values())
verdict = "PASS" if pa and pb else ("FAIL" if nf >= 3 else "INCONCLUSIVE")
out += [f"Gate (a) M1/M1-ms n90 ≤ best subspace baseline: {ga} → {pa}",
        f"Gate (b) G01/G05, n ≥ 4096, lowest risk with paired 95 % t lower bound > 0 vs best comparator: " +
        "; ".join(f"{M}: {v[0]} {v[1]}" for M, v in gb.items()) + f" → {pb}",
        f"Fail rule: baselines matching M on n90 and risk at n={NS[-1]}: {fl} ({nf} generators)", f"**Verdict: {verdict}**"]
(H / "D04D_TABLES.md").write_text("\n".join(out) + "\n")
json.dump(dict(verdict=verdict, gate_a=ga, gate_b={k: v[0] for k, v in gb.items()}, fail_rule=fl, failures=len(fails)),
          open(H / "verdict.json", "w"), indent=1)
print("\n".join(out))
