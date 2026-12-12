"""D02-S analysis per protocol.md -> D02_TABLES.md, verdict.json. Usage: analyse_d02.py <dir with full_w*.jsonl>"""
import glob, json, sys, collections
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else str(H / "raw")
ARMS = ["B0", "B1", "B2", "M1", "M2", "M2-noDiv", "M1-randRel", "M2-qIndep"]
T02 = ["bank_p01", "bank_p05", "bank_p20", "sick", "creditcard", "kick"]
R = [json.loads(l) for f in sorted(glob.glob(f"{SRC}/full_w*.jsonl")) for l in open(f)]
fails = [r for r in R if r.get("status") != "ROW"]
best = {}
for r in R:
    if r.get("status") == "ROW": best[(r["case"], r["rep"], r["budget"], r["arm"])] = r
cases = sorted({k[0] for k in best}); budgets = sorted({k[2] for k in best if k[2] > 0})


def L(c, rep, b, a):
    r = best.get((c, rep, 0 if a == "B0" else b, a)); return None if r is None else r["loss"]


def effect(c, b, a, comp):
    v = [1 - L(c, r, b, a) / L(c, r, b, comp) for r in range(3) if L(c, r, b, a) is not None and L(c, r, b, comp) is not None]
    return float(np.mean(v)) if v else None


def tint(v):
    v = np.array([x for x in v if x is not None]); n = len(v)
    if n < 2: return (np.nan,) * 3 + (n,)
    m, se = v.mean(), v.std(ddof=1) / np.sqrt(n); h = stats.t.ppf(.975, n - 1) * se
    return m, m - h, m + h, n


out = ["# D02-S tables\n", f"Rows: {len(R)}; implementation failures: {len(fails)} "
       + str(sorted({(f['case'], f['arm']) for f in fails}))[:600], ""]
for b in budgets:
    out += [f"## Budget {b}: mean loss over reps (B0 = full pool, not budget-matched)\n",
            "| case | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
    for c in cases:
        cells = []
        for a in ARMS:
            v = [L(c, r, b, a) for r in range(3)]; v = [x for x in v if x is not None]
            cells.append(f"{np.mean(v):.4g}" if v else "—")
        out.append(f"| {c} | " + " | ".join(cells) + " |")
    out.append("")
gate = {}
for b in budgets:
    out += [f"## Budget {b}: dataset-level relative loss reduction, 95 % t-interval over cases\n",
            "| arm | vs B1 | vs B2 | vs B0 (full) |", "|---|---|---|---|"]
    for a in ["B2", "M1", "M2", "M2-noDiv", "M1-randRel", "M2-qIndep"]:
        cells = []
        for comp in ["B1", "B2", "B0"]:
            if comp == a: cells.append("—"); continue
            m, lo, hi, n = tint([effect(c, b, a, comp) for c in cases])
            cells.append(f"{100*m:+.1f} % [{100*lo:+.1f}, {100*hi:+.1f}] (n={n})")
            if b == 512: gate[(a, comp)] = (m, lo, hi, n)
        out.append(f"| {a} | " + " | ".join(cells) + " |")
    out.append("")
# rare-class collapse (budget 512, T02 cases)
out += ["## Rare-class coverage at budget 512: min over clusters of context class fraction / pool fraction\n",
        "| case | " + " | ".join(ARMS[1:]) + " |", "|---" * len(ARMS) + "|"]
collapse = {}
for c in T02:
    cells = []
    for a in ARMS[1:]:
        v = [best[(c, r, 512, a)]["diag"].get("min_class_ratio") for r in range(3) if (c, r, 512, a) in best]
        v = [x for x in v if x is not None]
        cells.append(f"{min(v):.2f}" if v else "—")
        if a in ("M1", "M2") and v: collapse[(c, a)] = min(v)
    out.append(f"| {c} | " + " | ".join(cells) + " |")
win = {a: gate.get((a, "B1"), (np.nan,) * 4)[1] > 0 for a in ("M1", "M2")}
lose = {a: gate.get((a, "B1"), (np.nan,) * 4)[2] < 0 or gate.get((a, "B1"), (0,) * 4)[0] <= 0 for a in ("M1", "M2")}
okcov = {a: all(v >= .5 for (c, aa), v in collapse.items() if aa == a) for a in ("M1", "M2")}
if any(win[a] and okcov[a] for a in win): verdict = "INCONCLUSIVE (capped: B3 NOT_RUN; M1/M2 beats B1)"
else: verdict = "FAIL"  # protocol: interval includes 0 / favours B1, or rare classes dropped
out += ["", f"Gate (budget 512): beats B1 with interval > 0: {win}; coverage ≥ 0.5 on T02: {okcov}; "
        f"no gain vs B1 (mean ≤ 0 or interval < 0): {lose}.", f"**Verdict: {verdict}**"]
(H / "D02_TABLES.md").write_text("\n".join(out) + "\n")
json.dump(dict(verdict=verdict, gate={f"{a}_vs_{c}": v for (a, c), v in gate.items()}, coverage={f"{c}_{a}": v for (c, a), v in collapse.items()},
               failures=len(fails)), open(H / "verdict.json", "w"), indent=1, default=float)
print("\n".join(out))
