"""D03-S analysis per protocol.md -> D03_TABLES.md, verdict.json"""
import json, collections
from pathlib import Path
import numpy as np
H = Path(__file__).parent
ARMS = ["B0", "B1", "M1", "M1-num", "M1-numcat", "M1-iso", "LGB"]
R = [json.loads(l) for l in open(H / "raw/full.jsonl")]
fails = [r for r in R if r["status"] != "ROW"]; R = [r for r in R if r["status"] == "ROW"]
cell = collections.defaultdict(list)
for r in R: cell[(r["kind"], r["task_id"], r["unit"][3])].append(r)


def mean(rs, arm, k="loss"):
    v = [r[arm][k] for r in rs if r.get(arm)]
    return float(np.mean(v)) if v else float("nan")


L = ["# D03-S tables\n", f"Implementation failures: {len(fails)} " + str([f['unit'] for f in fails]), "",
     "## Mean loss over 3 reps (RMSE; Brier for kick) and gap closed by M1 = (B0 − M1)/(B0 − LGB)\n",
     "| cell | reps | " + " | ".join(ARMS) + " | gap closed M1 | gap closed B1 |", "|---" * (len(ARMS) + 4) + "|"]
T06 = {}
for key in sorted(cell, key=lambda k: (k[0] != "syn", k[1], k[2])):
    rs = cell[key]; m = {a: mean(rs, a) for a in ARMS}; gap = m["B0"] - m["LGB"]
    gc = (m["B0"] - m["M1"]) / gap if gap > 0 else None; gb = (m["B0"] - m["B1"]) / gap if gap > 0 else None
    if key[0] == "real": T06[key] = dict(m=m, gc=gc, rt_m1=sum(r["M1"]["time_s"] for r in rs), rt_b0=sum(r["B0"]["time_s"] for r in rs),
                                          peak=max(r["M1"]["peak_mb"] for r in rs))
    L.append(f"| {key[1]} n={key[2]} | {len(rs)} | " + " | ".join(f"{m[a]:.4g}" for a in ARMS) +
             f" | {'no gap' if gc is None else f'{100*gc:.0f} %'} | {'—' if gb is None else f'{100*gb:.0f} %'} |")
L += ["\n## Runtime (s, mean per unit) and peak traced memory (MB, max)\n", "| cell | " + " | ".join(ARMS) + " | M1 peak MB |", "|---" * (len(ARMS) + 2) + "|"]
for key in sorted(cell, key=lambda k: (k[0] != "syn", k[1], k[2])):
    rs = cell[key]
    L.append(f"| {key[1]} n={key[2]} | " + " | ".join(f"{mean(rs, a, 'time_s'):.2f}" for a in ARMS) + f" | {max(r['M1']['peak_mb'] for r in rs):.0f} |")
nys = [r for r in R if "M1-nys" in r]
if nys:
    L.append(f"\nNyström (diamonds n=5000): M1-nys loss {np.mean([r['M1-nys']['loss'] for r in nys]):.4g} vs exact M1 "
             f"{np.mean([r['M1']['loss'] for r in nys]):.4g}; time {np.mean([r['M1-nys']['time_s'] for r in nys]):.1f}s vs {np.mean([r['M1']['time_s'] for r in nys]):.1f}s")
withgap = [v["gc"] for v in T06.values() if v["gc"] is not None]
better = sum(v["m"]["M1"] < v["m"]["B0"] for v in T06.values())
rt = sum(v["rt_m1"] for v in T06.values()) / sum(v["rt_b0"] for v in T06.values())
peak = max(v["peak"] for v in T06.values())
mg = float(np.mean(withgap)) if withgap else float("nan")
if better < 6 or rt > 3 or peak > 2048: verdict = "FAIL"
elif mg >= .25: verdict = "PASS"
else: verdict = "INCONCLUSIVE"
L += [f"\nT06 cells: {len(T06)}; with a gap: {len(withgap)}; mean gap closed {100*mg:.1f} %; M1 < B0 in {better}/{len(T06)};",
      f"runtime ratio M1/B0 (total over T06) {rt:.2f}; M1 peak traced memory {peak:.0f} MB.", f"**Verdict: {verdict}**"]
(H / "D03_TABLES.md").write_text("\n".join(L) + "\n")
json.dump(dict(verdict=verdict, mean_gap_closed=mg, cells_with_gap=len(withgap), m1_better=better, n_cells=len(T06),
               runtime_ratio=rt, peak_mb=peak, failures=len(fails)), open(H / "verdict.json", "w"), indent=1)
print("\n".join(L))
