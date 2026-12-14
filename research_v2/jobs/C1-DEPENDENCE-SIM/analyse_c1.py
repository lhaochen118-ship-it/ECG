import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict
from research_v2.lib.eproc import wilson
PH = sys.argv[1] if len(sys.argv) > 1 else "s1"
R = [json.loads(l) for l in open(HERE / f"raw/{PH}.jsonl")]
rows = []; mis = []
for r in R:
    lbl = f"{r['design']}({r['par']})"
    rows.append([lbl, r["G"], r["delta"], r["method"], rate(r["rej"], r["R"]), r["median_stop"], r["units"]])
    if r["delta"] == 0 and r["method"] == "D10" and wilson(r["rej"], r["R"])[0] > .05: mis.append(f"{lbl} G={r['G']}: {r['rej']}/{r['R']}")
verdict = "PASS" if mis else "FAIL"
md = [f"# C1-DEPENDENCE-SIM {PH.upper()} tables", "", md_table(["design", "G", "delta", "method", "rejections (Wilson)", "median stop", "units"], rows), "",
      "D10 miscalibrated cells (Wilson lower > .05): " + (", ".join(mis) or "none"), "",
      f"**Verdict: {verdict}** (PASS = a correction is worth building; a zero false-positive rate does not prove validity)"]
(HERE / ("C1_TABLES.md" if PH == "s1" else "C1_S2_TABLES.md")).write_text("\n".join(md) + "\n")
write_verdict(HERE / ("verdict.json" if PH == "s1" else "verdict_s2.json"), "C1-DEPENDENCE-SIM", verdict, stage=PH.upper(), d10_miscalibrated=mis)
print(verdict, mis)
