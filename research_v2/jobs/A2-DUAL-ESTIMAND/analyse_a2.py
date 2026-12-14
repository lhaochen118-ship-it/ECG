import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict

PH = sys.argv[1] if len(sys.argv) > 1 else "s1"
R = [json.loads(l) for l in open(HERE / f"raw/{PH}.jsonl")]
GREV = 200 if PH == "s2" else 100
rows, fails, notes = [], [], []
for r in R:
    n = r["R"]; k = r["rej"]
    # false rejections for each method's own estimand (one-sided nulls Delta <= 0 and >= 0 where the truth is on the null side)
    def false(prefix, truth):
        f = 0; tags = []
        if truth <= 0: f += k[prefix + "_le"]; tags.append("le")
        if truth >= 0: f += k[prefix + "_ge"]; tags.append("ge")
        return f, tags
    fC, _ = false("C", r["dC"]); fP, _ = false("P", r["dP"]); fR, _ = false("row", r["dP"])
    rows.append([r["design"], r["cell"], r["G"], f"{r['dC']:+.4f}", f"{r['dP']:+.4f}", rate(fC, n), rate(fP, n), rate(fR, n),
                 rate(k["C_le"], n), rate(k["P_le"], n), f"{r['csC']['cover']}/{n}", f"{r['csP']['cover']}/{n}",
                 round(r["csC"]["width"], 3), round(r["csP"]["width"], 3), k["bootC_pos"], k["bootP_pos"]])
    if r["design"] != "S5":
        for nm, f in (("C-ep", fC), ("P-ep", fP)):
            if not calibrated(f, n): fails.append(f"{nm} miscalibrated {r['design']}/{r['cell']}/G{r['G']}: {f}/{n}")
    if r["cell"] == "reversal" and r["G"] == GREV and r["design"] == "S2":
        if k["C_le"] / n < .8: fails.append(f"reversal: C-ep detects Delta_C>0 only {k['C_le']}/{n}")
        if not calibrated(k["P_le"], n): fails.append(f"reversal: P-ep says Delta_P>0 {k['P_le']}/{n}")
        notes.append(f"reversal G={GREV}: C-ep pos {k['C_le']}/{n}; P-ep pos {k['P_le']}/{n}, P-ep neg {k['P_ge']}/{n}; CS_P neg {r['csP']['neg']}/{n}")
    if r["design"] == "S5":
        notes.append(f"S5 {r['cell']} G={r['G']} (true dP {r['dP']:+.4f}; {r['capped_frac']:.2f} groups > cap): "
                     + ", ".join(f"{m} pos {k[m + '_le']}/{n}" for m in ("P", "clip", "halt", "trunc")))
s5_fail_shown = any(r["design"] == "S5" and r["cell"] == "nullP" and not calibrated(max(r["rej"]["clip_le"], r["rej"]["trunc_le"], r["rej"]["halt_le"]), r["R"]) for r in R)
if not s5_fail_shown: notes.append("S5: wrong-cap methods did NOT show miscalibration at S1")
verdict = "PASS" if not fails else "FAIL"
hdr = ["design", "cell", "G", "dC", "dP", "C-ep false", "P-ep false", "row-naive false", "C-ep rej<=0", "P-ep rej<=0",
       "CS_C cover", "CS_P cover", "CS_C width", "CS_P width", "bootC pos", "bootP pos"]
md = [f"# A2-DUAL-ESTIMAND {PH.upper()} tables", "", md_table(hdr, rows), "", "## Notes", *[f"- {x}" for x in notes], "", "## Gate failures", *([f"- {x}" for x in fails] or ["- none"]), "", f"**Verdict: {verdict}**"]
(HERE / ("A2_TABLES.md" if PH == "s1" else "A2_S2_TABLES.md")).write_text("\n".join(md) + "\n")
write_verdict(HERE / ("verdict.json" if PH == "s1" else "verdict_s2.json"), "A2-DUAL-ESTIMAND", verdict, stage=PH.upper(), failures=fails, notes=notes, s5_failure_shown=s5_fail_shown)
print(verdict, fails, notes)
