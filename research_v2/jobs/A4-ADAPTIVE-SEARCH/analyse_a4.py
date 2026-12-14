import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import rate, calibrated, md_table, write_verdict
PH = sys.argv[1] if len(sys.argv) > 1 else "s1"
R = [json.loads(l) for l in open(HERE / f"raw/{PH}.jsonl")]
rows = []; fails = []
for r in R:
    n = r["R"]; c = f"{r['cell']}/K{r['K']}/C{r['C']}"
    rows.append([c] + [rate(r[a + "_false"], n) for a in ("naive", "sonly", "bonf", "preq")] +
                [rate(r[a + "_true"], n) for a in ("naive", "sonly", "bonf", "preq")] + [rate(r["preq_promote"], n), f"{r['preq_policy_tg_mean']:+.4f}"])
    if r["cell"] != "POS":
        for a in ("sonly", "bonf"):
            if not calibrated(r[a + "_false"], n): fails.append(f"{a} FWER {c}: {r[a + '_false']}/{n}")
        if not calibrated(r["preq_promote"], n): fails.append(f"preq policy rejections {c}: {r['preq_promote']}/{n}")
verdict = "PASS" if not fails else "FAIL"
hdr = ["cell", "naive FWER", "S-only FWER", "alpha/KC FWER", "preq frozen false", "naive power", "S-only power", "alpha/KC power",
       "preq power", "preq policy rejections", "preq policy mean true gain"]
md = [f"# A4-ADAPTIVE-SEARCH {PH.upper()} tables", "", md_table(hdr, rows), "", "Gate failures: " + (", ".join(fails) or "none"), "", f"**Verdict: {verdict}**"]
(HERE / ("A4_TABLES.md" if PH == "s1" else "A4_S2_TABLES.md")).write_text("\n".join(md) + "\n")
write_verdict(HERE / ("verdict.json" if PH == "s1" else "verdict_s2.json"), "A4-ADAPTIVE-SEARCH", verdict, stage=PH.upper(), failures=fails)
print(verdict, fails)
