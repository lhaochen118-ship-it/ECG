"""Parse JUnit XML of the W0/W1 suites into summary.json and verdict.json (written before the full run)."""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

d = Path(__file__).parent
cases = []
for x in sorted(d.glob("junit_*.xml")):
    for tc in ET.parse(x).getroot().iter("testcase"):
        st = "passed"
        if tc.find("failure") is not None or tc.find("error") is not None:
            st = "failed"
        elif tc.find("skipped") is not None:
            st = "skipped"
        cases.append(dict(file=x.name, name=tc.get("name"), time_s=float(tc.get("time", 0)), status=st))
ids = {}
for c in cases:
    m = re.search(r"(C0|E0|P0|S0)_(\d\d)", c["name"])
    tid = f"{m.group(1)}-{m.group(2)}" if m else "SPEC-REF"
    ids.setdefault(tid, []).append(c)
verdict = {t: ("PASS" if all(c["status"] == "passed" for c in cs) else "FAIL") for t, cs in sorted(ids.items())}
(d / "summary.json").write_text(json.dumps(dict(cases=cases, n=len(cases),
                                                n_failed=sum(c["status"] != "passed" for c in cases)), indent=1))
(d / "verdict.json").write_text(json.dumps(verdict, indent=1))
print(json.dumps(verdict))
sys.exit(0 if all(v == "PASS" for v in verdict.values()) else 1)
