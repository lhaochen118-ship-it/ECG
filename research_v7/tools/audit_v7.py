"""V7 completeness audit: every job has protocol/analysis/lock (verifying), full verdict or a NOT_RUN record, REPORT.md;
top-level V7 documents exist and mention every job; pointers from CLAUDE.md/STATE/DECISIONS present.
Usage: python research_v7/tools/audit_v7.py   (exit 1 on any FAIL)"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V7 = ROOT / "research_v7"
JOBS = ["X0-AUDIT", "X1-CORRECTNESS", "X2-SYNTH", "X3-DEV", "X4-CONFIRM", "X5-VARIANTS", "X6-FRESH"]
DOCS = ["STATUS_V7.md", "HANDOFF_V7.md", "FINAL_REPORT_V7.md", "NEXT_BATCH_IDEAS_V7.md", "RECLASSIFICATION_V7.md", "OPS_RULES_V7.md",
        "REPRODUCE_V7.md", "PAPER_NOTES_V7.md"]
res = []


def chk(name, ok, note=""):
    res.append((name, bool(ok), note))


sys.path.insert(0, str(ROOT))
from research_v7.common.lock import verify  # noqa: E402

for j in JOBS:
    d = V7 / "results" / j
    for f in ("protocol.md", "analysis.py", "LOCK.json", "REPORT.md"):
        chk(f"{j}/{f}", (d / f).exists())
    ok, bad = verify(d)
    chk(f"{j} lock verifies", ok, ";".join(bad)[:200])
    vf = d / "verdict_full.json"
    nr = d / "NOT_RUN.md"
    chk(f"{j} full verdict or NOT_RUN", vf.exists() or nr.exists())
    if vf.exists():
        v = json.loads(vf.read_text())
        rep = (d / "REPORT.md").read_text() if (d / "REPORT.md").exists() else ""
        for k in v:
            chk(f"{j} REPORT mentions {k}", k in rep)
for f in DOCS:
    chk(f"doc {f}", (V7 / f).exists())
if (V7 / "STATUS_V7.md").exists():
    s = (V7 / "STATUS_V7.md").read_text()
    for j in JOBS:
        chk(f"STATUS mentions {j}", j in s)
chk("CLAUDE.md points to V7", "research_v7/HANDOFF_V7.md" in (ROOT / "CLAUDE.md").read_text())
for dd in ("D-031", "D-032", "D-033", "D-034"):
    chk(f"DECISIONS {dd}", dd in (ROOT / "state/DECISIONS.md").read_text())
chk("STATE mentions V7", "V7" in (ROOT / "state/STATE.md").read_text())
for p in ("knowledge/findings/negative_findings/ecg_v7.md", "knowledge/findings/positive_findings/ecg_v7.md",
          "docs/chat_archive/SESSION_2026-12-16_V7.md"):
    chk(p, (ROOT / p).exists())
g = subprocess.run(["git", "grep", "-nE", "KGAT_[A-Za-z0-9]{6}"], cwd=ROOT, capture_output=True, text=True).stdout
for rc in (V7 / "results/REPRO_CHECK.json", ROOT / "research_v6/results/REPRO_CHECK.json"):
    chk(f"{rc.relative_to(ROOT)} all identical",
        rc.exists() and all(r["ok"] for v in json.loads(rc.read_text()).values() for r in v))
chk("no Kaggle token in tree", g.strip() == "")
nf = [r for r in res if not r[1]]
for n, ok, note in res:
    if not ok:
        print("FAIL", n, note)
print(f"{len(res)} items, {len(nf)} FAIL")
sys.exit(1 if nf else 0)
