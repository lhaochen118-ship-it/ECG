"""D09-S analysis per protocol.md -> D09_TABLES.md, verdict.json. Usage: analyse_d09.py <dir with full_w*.jsonl>"""
import glob, json, sys, collections
from pathlib import Path
import numpy as np
H = Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else str(H / "raw")
TASKS = ["bank_customer_churn", "diamonds", "kick", "click_prediction", "pbcseq", "moneyball", "electricity_nsw", "online_news"]
RARE, GROUP = ["kick", "click_prediction"], ["pbcseq", "moneyball"]
ARMS = ["B1", "B2", "B3", "M1", "M1-noDiv"]; FR = [0.1, 0.25, 0.5]
R = [json.loads(l) for f in sorted(glob.glob(f"{SRC}/full_w*.jsonl")) for l in open(f)]
fails = [r for r in R if r.get("status") != "ROW"]
c = {}
for r in R:
    if r.get("status") == "ROW": c[(r["task_id"], r["rep"], r["frac"], r["arm"])] = r


def g(t, rep, f, a, k="loss"):
    r = c.get((t, rep, 0.0 if a == "B0" else f, a)); return None if r is None else r.get(k)


def deg(t, f, a):
    v = [g(t, r, f, a) / g(t, r, f, "B0") - 1 for r in range(3) if g(t, r, f, a) is not None and g(t, r, f, "B0")]
    return float(np.mean(v)) if v else None


def mk(t, f, a, k):
    v = [g(t, r, f, a, k) for r in range(3)]; v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


out = ["# D09-S tables\n", f"Rows {len(R)}; implementation failures {len(fails)} {sorted({(f['task_id'], f['arm']) for f in fails})}", ""]
for f in FR:
    out += [f"## Budget {int(f*100)} %: relative degradation vs B0 (mean of 3 reps)\n", "| task | " + " | ".join(ARMS) + " |", "|---" * (len(ARMS) + 1) + "|"]
    for t in TASKS:
        out.append(f"| {t} | " + " | ".join("—" if deg(t, f, a) is None else f"{100*deg(t, f, a):+.2f} %" for a in ARMS) + " |")
    out.append("")
f = 0.25
out += ["## Budget 25 %: diagnostics (mean over reps)\n", "| task | arm | minority recall | worst-group loss | select s | infer s | B0 infer s |", "|---" * 7 + "|"]
for t in TASKS:
    for a in ["B0"] + ARMS:
        out.append(f"| {t} | {a} | " + " | ".join("—" if mk(t, f, a, k) is None else f"{mk(t, f, a, k):.4g}"
                   for k in ("minority_recall", "worst_group_loss", "select_s", "infer_s")) + f" | {mk(t, f, 'B0', 'infer_s') or float('nan'):.3g} |")
ok1 = {t: (deg(t, f, "M1") is not None and deg(t, f, "M1") <= .01) for t in TASKS}
tm = {t: (mk(t, f, "M1", "select_s") or 0) + (mk(t, f, "M1", "infer_s") or np.inf) < (mk(t, f, "B0", "infer_s") or 0) for t in TASKS}
rec = {t: (mk(t, f, "B0", "minority_recall") or 0) - (mk(t, f, "M1", "minority_recall") or 0) for t in RARE}
wg = {t: (mk(t, f, "M1", "worst_group_loss") or np.inf) / (mk(t, f, "B0", "worst_group_loss") or np.nan) - 1 for t in GROUP}
good = [t for t in TASKS if ok1[t] and tm[t]]
rec_ok = all(v <= .05 for v in rec.values()); wg_ok = all(v <= .05 for v in wg.values())
b1_also = [t for t in good if deg(t, f, "B1") is not None and deg(t, f, "B1") <= .01]
if len(good) >= 2 and rec_ok and wg_ok: verdict = "PASS"
elif not rec_ok or not wg_ok or not any(tm.values()): verdict = "FAIL"
else: verdict = "INCONCLUSIVE"
out += ["", f"M1 ≤ 1 % degradation at 25 %: {[t for t in TASKS if ok1[t]]}; with selection+inference < B0 inference: {good}",
        f"Minority recall drop (B0 − M1, points): { {k: round(100*v, 2) for k, v in rec.items()} } ok={rec_ok}",
        f"Worst-group loss increase vs B0: { {k: round(100*v, 2) for k, v in wg.items()} } % ok={wg_ok}",
        f"Attribution: B1 (random) also ≤ 1 % on {b1_also} → no credit to M1 there.", f"**Verdict: {verdict}**"]
(H / "D09_TABLES.md").write_text("\n".join(out) + "\n")
json.dump(dict(verdict=verdict, good=good, recall_drop=rec, worst_group=wg, b1_also=b1_also, failures=len(fails)),
          open(H / "verdict.json", "w"), indent=1)
print("\n".join(out))
