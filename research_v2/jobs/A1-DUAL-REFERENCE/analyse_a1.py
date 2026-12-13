import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict
from research_v2.lib.eproc import wilson
R = [json.loads(l) for l in open(HERE / "raw/s1.jsonl")]
rows = []; fails = []; misread_cells = []
for r in R:
    n = r["R"]; c = f"{r['scenario']}/G{r['G']}/{r['sizes']}"
    rows.append([c, f"{r['mean_tg_inc']:+.3f}", f"{r['mean_tg_anc']:+.4f}", rate(r["A_promote"], n), rate(r["A_misread"], n),
                 rate(r["B_falseFS"], n), rate(r["C_falseFS"], n), rate(r["B_falseSR"], n), rate(r["B_FS"], n), rate(r["B_promote"], n),
                 rate(r["D_false_vs_anc"], n), rate(r["E_falseFS"], n), rate(r["E_falseSR"], n)])
    if r["scenario"] in ("S1", "S2", "S4"):
        for k in ("B_falseFS", "C_falseFS"):
            if not calibrated(r[k], n): fails.append(f"{k} {c}: {r[k]}/{n}")
    if r["scenario"] == "S1" and wilson(r["A_misread"], n)[0] > .05: misread_cells.append(c)
if not misread_cells: fails.append("no S1 cell where incumbent-only promotion is misread as feature signal (semantic gap not shown)")
pos = [r for r in R if r["scenario"] == "S3" and r["G"] == 60 and r["sizes"] == "bal"]
if not pos or pos[0]["B_FS"] / pos[0]["R"] < .5: fails.append("S3 FS power < .5 at G=60 balanced")
verdict = "PASS" if not fails else "FAIL"
hdr = ["cell", "true gain vs inc", "true gain vs anc", "A promote", "A misread (gain vs anc<=0)", "B false FS", "C false FS",
       "B false SR", "B FS (power)", "B promote", "D false vs anc", "E false FS", "E false SR"]
md = ["# A1-DUAL-REFERENCE S1 tables", "", md_table(hdr, rows), "", f"S1 cells with misread above alpha: {misread_cells}", "",
      "Gate failures: " + (", ".join(fails) or "none"), "", f"**Verdict: {verdict}**"]
(HERE / "A1_TABLES.md").write_text("\n".join(md) + "\n")
write_verdict(HERE / "verdict.json", "A1-DUAL-REFERENCE", verdict, stage="S1", failures=fails, misread_cells=misread_cells)
print(verdict, fails)
