"""D04-S analysis per protocol.md -> D04_TABLES.md, verdict.json"""
import json, collections, statistics as st
from pathlib import Path
import numpy as np
from scipy import stats
H = Path(__file__).parent
S = [json.loads(l) for l in open(H / "raw/synth.jsonl")]
ok = {(r["gen"], r["n"], r["seed"], r["arm"]): r for r in S if r["status"] == "ROW"}
GENS, NS, seeds = ["G01", "G02", "G03", "G04", "G05"], [256, 1024, 4096], [0, 1, 2]
ARMS = ["B0", "B1", "B2", "B3", "M1", "M1-r1", "M1-r2", "M1-r4", "M1-rand", "M1-dense", "M1-linhead"]
m = lambda g, n, a, f="risk": st.mean(ok[(g, n, s, a)][f] for s in seeds)
L = ["# D04-S tables\n", f"Synthetic: {len(S)} units, {sum(r['status'] != 'ROW' for r in S)} failures (Kaggle RTX kernel, CPU).\n",
     "## Mean test risk (MSE; Brier for G02), 3 seeds\n", "| gen | n | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 2) + "|"]
for g in GENS:
    for n in NS: L.append(f"| {g} | {n} | " + " | ".join(f"{m(g,n,a):.4f}" for a in ARMS) + " |")
L += ["\n## Subspace capture (mean over seeds; chance = r̂/d)\n", "| gen | n | B3 RFM | M1 (rank) | M1-rand | M1-dense | chance(M1) |", "|---|---|---|---|---|---|---|"]
for g in GENS:
    for n in NS:
        rk = [ok[(g, n, s, "M1")]["rank"] for s in seeds]
        L.append(f"| {g} | {n} | {m(g,n,'B3','capture'):.3f} | {m(g,n,'M1','capture'):.3f} ({rk}) | {m(g,n,'M1-rand','capture'):.3f} | "
                 f"{m(g,n,'M1-dense','capture'):.3f} | {m(g,n,'M1','chance'):.3f} |")
L += ["\n## Gate (high-dimensional regimes G01, G05)\n", "| gen | n | best baseline | M1 rel. reduction [t-CI] | seeds agree | M1 capture ≥ max(.5, 5×chance) all seeds | > M1-rand all seeds | M1 vs RFM |", "|---|---|---|---|---|---|---|---|"]
passes, rfm_ge = [], []
for g in ("G01", "G05"):
    for n in NS:
        b = min(["B0", "B1", "B2", "B3"], key=lambda a: m(g, n, a))
        d = np.array([1 - ok[(g, n, s, "M1")]["risk"] / ok[(g, n, s, b)]["risk"] for s in seeds])
        h = stats.t.ppf(.975, 2) * d.std(ddof=1) / np.sqrt(3)
        agree = bool((d > 0).all())
        cap = all(ok[(g, n, s, "M1")]["capture"] >= max(.5, 5 * ok[(g, n, s, "M1")]["chance"]) for s in seeds)
        gtr = all(ok[(g, n, s, "M1")]["capture"] > ok[(g, n, s, "M1-rand")]["capture"] for s in seeds)
        vr = 1 - m(g, n, "M1") / m(g, n, "B3")
        rfm_ge.append(m(g, n, "B3") <= m(g, n, "M1"))
        if d.mean() >= .05 and agree and cap and gtr: passes.append(f"{g}/n={n}")
        L.append(f"| {g} | {n} | {b} {m(g,n,b):.4f} | {100*d.mean():+.1f} % [{100*(d.mean()-h):+.1f}, {100*(d.mean()+h):+.1f}] | {agree} | {cap} | {gtr} | {100*vr:+.1f} % |")
anycap = any(all(ok[(g, n, s, "M1")]["capture"] >= max(.5, 5 * ok[(g, n, s, "M1")]["chance"]) for s in seeds) for g in ("G01", "G05") for n in NS)
verdict = "PASS" if passes else ("FAIL" if all(rfm_ge) or not anycap else "INCONCLUSIVE")
L += [f"\nRegimes passing: {passes}. RFM ≥ M1 in every high-dim regime: {all(rfm_ge)}. M1 reaches the capture threshold somewhere: {anycap}. **Verdict: {verdict}**"]
# stress
T = [json.loads(l) for l in open(H / "raw/stress.jsonl")]
L += ["\n## Stress G05, d = 500, n = 1,024 (reported, not gated)\n", "| arm | risk | capture |", "|---|---|---|"]
for a in ARMS:
    R = [r for r in T if r.get("arm") == a and r["status"] == "ROW"]
    if R: L.append(f"| {a} | {st.mean(r['risk'] for r in R):.4f} | {st.mean(r['capture'] for r in R if r['capture'] is not None) if any(r['capture'] is not None for r in R) else float('nan'):.3f} |")
# real
rp = H / "raw/real.jsonl"
if rp.exists():
    R = [json.loads(l) for l in open(rp)]
    L += ["\n## Real tasks (reported, not gated): mean primary metric over reps\n", "| task | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
    for slug in ("bioresponse", "ova_breast", "santander_value", "hiva_agnostic"):
        cells = []
        for a in ARMS:
            V = [r for r in R if r.get("slug") == slug and r.get("arm") == a]
            okv = [r["metrics"].get("logloss", r["metrics"].get("rmse")) for r in V if r["status"] == "ROW"]
            cells.append(f"{st.mean(okv):.4g}" if len(okv) == 3 else (V[0]["status"] if V and V[0]["status"] != "ROW" else f"{len(okv)}/3"))
        L.append(f"| {slug} | " + " | ".join(cells) + " |")
    L.append(f"\nReal-task failures: {[(r.get('unit'), r.get('error','')[:80]) for r in R if r['status'] == 'IMPLEMENTATION_FAILURE']}")
(H / "D04_TABLES.md").write_text("\n".join(L) + "\n")
json.dump({"verdict": verdict, "passing_regimes": passes, "rfm_ge_all": all(rfm_ge), "any_capture": anycap}, open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
