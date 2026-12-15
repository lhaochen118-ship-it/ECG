"""Mechanical completeness audit of the V6.0 SABER run. Run before every push / PR:
    python research_v6/tools/audit_v6.py [--transcript <session.jsonl>]
Writes research_v6/AUDIT_CHECKLIST_V6.md; exits 1 if any item FAILs. Add a new item whenever a new artefact type appears."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V6 = ROOT / "research_v6"
R = V6 / "results"
items = []


def check(group, name, ok, detail=""):
    items.append((group, name, bool(ok), str(detail)[:300]))


def txt(p):
    p = ROOT / p
    return p.read_text() if p.exists() else ""


# 1. every registered test id has a verdict in STATUS_V6.md
reg = json.loads(txt("research_v6/spec/TEST_CASE_REGISTRY_V6.0.json"))
ids = []


def walk(o):
    if isinstance(o, dict):
        if "test_id" in o:
            ids.append(o["test_id"])
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


walk(reg)
st = txt("research_v6/STATUS_V6.md")
miss = [t for t in ids if t not in st]
check("tests", f"all {len(ids)} registry test IDs in STATUS_V6.md", ids and not miss, ",".join(miss))

# 2. per-job artefacts
JOBS = {"W0-AUDIT": "full", "W1-CORRECTNESS": "full", "W2-SYNTH": "full", "W3-DEV": "full"}
for j, lvl in JOBS.items():
    d = R / j
    for f in ("protocol.md", "analysis.py", "LOCK.json", "protocol.sha256", "REPORT.md"):
        check("job:" + j, f, (d / f).exists())
    check("job:" + j, f"verdict_{lvl}.json", (d / f"verdict_{lvl}.json").exists())
    check("job:" + j, f"summary_{lvl}.json", (d / f"summary_{lvl}.json").exists())
    check("job:" + j, f"raw/{lvl}/", (d / "raw" / lvl).is_dir())
    check("job:" + j, "mentioned in HANDOFF_V6.md", j in txt("research_v6/HANDOFF_V6.md"))
    lk = subprocess.run([sys.executable, "-c", f"from research_v6.common.lock import verify; print(verify('{d}')[0])"],
                        cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check("job:" + j, "lock verifies", lk == "True", lk)
check("job:W2-SYNTH", "SCREENING_RESULT.md", (R / "W2-SYNTH/SCREENING_RESULT.md").exists())
check("job:W0", "NOVELTY_MATRIX_V6.md", (R / "W0/NOVELTY_MATRIX_V6.md").exists())

# 3. documents and required keywords
DOCS = {
    "research_v6/HANDOFF_V6.md": ["Bối cảnh", "Kết quả", "Giả thuyết", "Suy luận", "Hướng", "Sai lệch", "W2-A1",
                                  "S1-19", "mass_coverage", "WLTT", "L_w", "W4", "NEXT_BATCH_IDEAS"],
    "research_v6/STATUS_V6.md": ["W0", "W1", "W2", "W3", "W4", "PASS", "FAIL"],
    "research_v6/FINAL_REPORT_V6.md": ["T1", "T6", "T7", "T8", "S1-04", "R3-", "recency"],
    "research_v6/THEOREMS_PROOFS_V6.md": ["T1", "T7"],
    "research_v6/NEXT_BATCH_IDEAS.md": ["I-01", "I-07"],
    "research_v6/OPS_RULES_V6.md": ["tiến độ"],
    "state/DECISIONS.md": ["D-028", "D-029"],
    "CLAUDE.md": ["HANDOFF_V6"],
    "knowledge/findings/negative_findings/ecg_v6.md": ["WLTT", "S1-04"],
    "knowledge/findings/positive_findings/ecg_v6.md": ["S1-14"],
}
for f, keys in DOCS.items():
    t = txt(f)
    check("doc", f + " exists", bool(t))
    for k in keys:
        check("doc", f"{f} contains '{k}'", k in t)

# 4. chat archive
arch = txt("docs/chat_archive/SESSION_2026-12-15_V6.md")
check("chat", "V6 archive exists", bool(arch))
tp = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--transcript"), None)
if tp and Path(tp).exists():
    owner = []
    for line in open(tp):
        try:
            r = json.loads(line)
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

# 5. git hygiene
st_out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
check("git", "no uncommitted changes (besides this checklist)",
      all(l.endswith("AUDIT_CHECKLIST_V6.md") for l in st_out.splitlines()), st_out[:200])
sec = subprocess.run(["git", "grep", "-nE", "KGAT_[A-Za-z0-9]{6}"], cwd=ROOT, capture_output=True, text=True).stdout
sec = [l for l in sec.splitlines() if "KGAT_[A-Za" not in l and "KGAT_…" not in l]
check("git", "no Kaggle token pattern in tracked files", not sec, "; ".join(sec[:3]))

fails = [i for i in items if not i[2]]
L = ["# AUDIT CHECKLIST V6 (sinh tự động bởi `research_v6/tools/audit_v6.py`)", "",
     f"Tổng {len(items)} mục; FAIL {len(fails)}.", "", "| nhóm | mục | kết quả | chi tiết |", "|---|---|---|---|"]
L += [f"| {g} | {n} | {'PASS' if ok else '**FAIL**'} | {d} |" for g, n, ok, d in items]
(V6 / "AUDIT_CHECKLIST_V6.md").write_text("\n".join(L) + "\n")
print(f"{len(items)} items, {len(fails)} FAIL")
for f in fails:
    print("FAIL", f[0], f[1], f[3])
sys.exit(1 if fails else 0)
