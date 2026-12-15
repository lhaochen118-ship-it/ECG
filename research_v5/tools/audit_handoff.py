"""Fixed, mechanical completeness audit of the V3->V5 handoff. Run before every push / PR:
    python research_v5/tools/audit_handoff.py [--transcript <session.jsonl>]
Writes research_v5/AUDIT_CHECKLIST.md and exits 1 if any item FAILs. Add a new item here whenever a new artefact
type or job appears, instead of auditing from memory."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V5 = ROOT / "research_v5"
R = V5 / "results"
items = []


def check(group, name, ok, detail=""):
    items.append((group, name, bool(ok), detail))


def txt(p):
    p = ROOT / p
    return p.read_text() if p.exists() else ""


# 1. every registered test ID has a verdict line in STATUS
reg = re.findall(r'"test_id": "([A-Z0-9-]+)"', txt("research_v5/spec/TEST_CASE_REGISTRY_V5.1.json"))
st = txt("research_v5/STATUS_V5.md")
cov = set()
for m in re.finditer(r"([A-Z]\d)-(\d\d)((?:\.\.\d\d)?(?:, ?\d\d)*)", st):
    pre, a, rest = m.group(1), int(m.group(2)), m.group(3)
    cov.add(f"{pre}-{a:02d}")
    r2 = re.match(r"\.\.(\d\d)", rest or "")
    if r2:
        cov.update(f"{pre}-{k:02d}" for k in range(a, int(r2.group(1)) + 1))
    cov.update(f"{pre}-{k}" for k in re.findall(r"(\d\d)", re.sub(r"^\.\.\d\d", "", rest or "")))
miss = sorted(set(reg) - cov)
check("tests", f"all {len(set(reg))} registry test IDs in STATUS_V5.md", not miss, ",".join(miss))

# 2. per-job artefacts (spec: protocol, sha256, raw, analysis, summary, verdict, REPORT, provenance)
JOBS = ["E1-DIRECT", "E1-E2E", "E2-CONTROLS", "P1-SIM", "S1-SIM", "E3-REAL", "E3b-REAL", "P2-REAL", "S2-REAL"]
for j in JOBS:
    d = R / j
    for f in ("protocol.md", "analysis.py", "LOCK.json", "protocol.sha256", "REPORT.md"):
        check("job:" + j, f, (d / f).exists())
    check("job:" + j, "verdict*.json", any(d.glob("verdict*.json")))
    check("job:" + j, "summary*.json", any(d.glob("summary*.json")))
    check("job:" + j, "raw/*/_runs.log (provenance)", any(d.glob("raw/*/_runs.log")))
    check("job:" + j, "mentioned in HANDOFF_V5.md", j.split("-")[0] in txt("research_v5/HANDOFF_V5.md"))
    lk = subprocess.run([sys.executable, "-c", f"from research_v5.common.lock import verify; print(verify('{d}')[0])"],
                        cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check("job:" + j, "lock verifies", lk == "True", lk)
check("job:W0-W1", "junit files", len(list((R / "W0-W1").glob("junit_*.xml"))) >= 4)
check("job:C0-03-REAL", "verdict PASS", '"PASS"' in txt("research_v5/results/C0-03-REAL/verdict.json"))
check("job:E3b-REAL", "FULL_RESULT.md", (R / "E3b-REAL/FULL_RESULT.md").exists())
check("job:E3b-REAL", "SCREENING_RESULT.md", (R / "E3b-REAL/SCREENING_RESULT.md").exists())
check("job:E3-REAL", "RED_FLAG_SCREENING.md", (R / "E3-REAL/RED_FLAG_SCREENING.md").exists())

# 3. handoff documents and their required sections / keywords
DOCS = {
    "research_v5/HANDOFF_V5.md": ["Bối cảnh", "E1b + F1", "Hạ tầng", "Kết quả", "Sai lệch", "Giả thuyết",
                                   "Suy luận", "Hướng phát triển", "Vận hành", "Bài học vận hành", "E3b",
                                   "red flag", "ScoreStop", "W4", "H-E6", "H-E7", "D-026", "SCREENING_RESULT", "FULL_RESULT"],
    "research_v5/STATUS_V5.md": ["E3b-01", "E3-01", "W4"],
    "research_v5/FINAL_REPORT_V5.md": ["Track E", "Track P", "Track S", "Trạng thái định lý", "E3b"],
    "research_v5/README.md": ["HANDOFF_V5", "FINAL_REPORT_V5", "DATA_USAGE_LEDGER", "restore_data"],
    "research_v5/DATA_USAGE_LEDGER.json": ["research_v5/E3-REAL"],
    "research_v3/GPU_TIMING_AND_NEXT_DIRECTION.md": ["66,2%", "J3.3"],
    "research_v3/STATUS_V3.md": ["D3b"],
    "research_v4/STATUS_V4.md": ["V5.1"],
    "state/DECISIONS.md": ["D-022", "D-023", "D-024", "D-025", "D-026", "D-027"],
    "state/STATE.md": ["research_v5"],
    "CLAUDE.md": ["HANDOFF_V5"],
    "docs/HANDOFF.md": ["HANDOFF_V5"],
    "knowledge/findings/negative_findings/ecg_v3_v4_v5.md": ["V5-E3", "V4-E1", "V3-A1"],
    "knowledge/findings/positive_findings/ecg_v3_v4_v5.md": ["V5-E2", "V3-D3b", "V5-E3b"],
    "research_v5/tools/restore_data.py": ["sha256"],
}
for f, keys in DOCS.items():
    t = txt(f)
    check("doc", f + " exists", bool(t))
    for k in keys:
        check("doc", f"{f} contains '{k}'", k in t)

# 4. chat archive covers every owner message of the session transcript
arch = txt("docs/chat_archive/SESSION_2026-12-14_V3_V4_V5.md")
check("chat", "archive exists", bool(arch))
tp = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--transcript"), None)
if tp and Path(tp).exists():
    owner = []
    for l in open(tp):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get("type") != "user":
            continue
        c = r.get("message", {}).get("content")
        t = c if isinstance(c, str) else "".join(x.get("text", "") for x in c or [] if isinstance(x, dict)
                                                 and x.get("type") == "text")
        s = t.lstrip()
        if s and not s.startswith(("<", "Stop hook", "[SYSTEM", "This session is being continued")) \
                and "KGAT_" not in s and "tool_use_id" not in s:
            owner.append(r.get("timestamp", ""))
    missing = [ts for ts in owner if ts and ts not in arch]
    check("chat", f"all {len(owner)} owner messages archived", not missing, ",".join(missing[:5]))

# 5. repository hygiene
st_out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
check("git", "no uncommitted changes (besides this checklist)",
      all(l.endswith("AUDIT_CHECKLIST.md") for l in st_out.splitlines()), st_out[:200])
sec = subprocess.run(["git", "grep", "-nE", "KGAT_[A-Za-z0-9]{6}"], cwd=ROOT, capture_output=True, text=True).stdout
sec = [l for l in sec.splitlines() if "KGAT_[A-Za" not in l and "KGAT_…" not in l]
check("git", "no Kaggle token pattern in tracked files", not sec, "; ".join(sec[:3]))
ahead = subprocess.run(["git", "rev-list", "--count", "@{u}..HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
check("git", "branch pushed (0 commits ahead of upstream)", ahead in ("0", ""), ahead)
subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=ROOT)
nm = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
check("git", "branch merged into main (0 commits not on main)", nm == "0", f"{nm} commits not on main")

# write
fails = [i for i in items if not i[2]]
L = ["# AUDIT CHECKLIST (sinh tự động bởi `research_v5/tools/audit_handoff.py`)", "",
     f"Tổng {len(items)} mục; FAIL {len(fails)}.", "", "| nhóm | mục | kết quả | chi tiết |", "|---|---|---|---|"]
L += [f"| {g} | {n} | {'PASS' if ok else '**FAIL**'} | {d} |" for g, n, ok, d in items]
(V5 / "AUDIT_CHECKLIST.md").write_text("\n".join(L) + "\n")
print(f"{len(items)} items, {len(fails)} FAIL")
for f in fails:
    print("FAIL", f[0], f[1], f[3])
sys.exit(1 if fails else 0)
