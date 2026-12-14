import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict
R = [json.loads(l) for l in open(HERE / "raw/s1.jsonl")]
fails = []; rows = []
ce = R[0]
if calibrated(ce["d10_rej"], ce["R"]): fails.append("counterexample 0 not reproduced")
for r in R[1:]:
    rows.append([r["p"], r["kind"], round(r["mean_Z"], 3), rate(r["d10_rej"], r["R"]), rate(r["route2_rej"], r["R"]),
                 round(r["route2_mean_M_T"], 3), rate(r["route1_rej"], r["R"]), r["route1_gap"], r["route1_blocks"]])
    if r["kind"] == "null":
        for k in ("route2_rej", "route1_rej"):
            if not calibrated(r[k], r["R"]): fails.append(f"{k} miscalibrated p={r['p']}")
verdict = "PASS" if not fails else "FAIL"
md = ["# C2 S1 numerical checks", "", f"Counterexample 0: D10 false promotions {rate(ce['d10_rej'], ce['R'])}", "",
      md_table(["p", "kind", "mean Z", "D10", "route 2", "route2 E[M_T]", "route 1", "gap", "blocks"], rows), "",
      "Failures: " + (", ".join(fails) or "none"), "", f"**Verdict: {verdict}** (theory: THEORY.md; no novelty claimed)"]
(HERE / "C2_TABLES.md").write_text("\n".join(md) + "\n")
write_verdict(HERE / "verdict.json", "C2-MIXING-THEORY", verdict, stage="S0+S1", failures=fails)
print(verdict, fails)
