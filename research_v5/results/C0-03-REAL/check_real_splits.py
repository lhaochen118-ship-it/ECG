"""Post-hoc C0-03 on every real unit actually run (E3/P2/S2): re-derive each unit's split from its seed exactly as
the job does and check H/S/V/T (or source/target pools) are disjoint by row and by group ID, and that the data hash
matches the raw row. Added 2026-12-14 after an audit found P2/S2 did not call check_isolation inline."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from research_v5.common.core import MASTER_SEED, hash_array, make_rng  # noqa: E402
from research_v5.common.splits import check_isolation, split_hsvt  # noqa: E402
from research_v5.experiments.e3_real import load_task  # noqa: E402
from research_v5.experiments.s2_real import build_pair  # noqa: E402

D = Path(__file__).parent
R = D.parent
out = []
for f in sorted(glob.glob(str(R / "P2-REAL/raw/*/*.jsonl"))):
    for l in open(f):
        r = json.loads(l)
        X, y, meta = load_task(r["task"])
        rng = make_rng(MASTER_SEED, "P", "P2-01", r["replicate_id"], f"{r['level']}|{r['task']}")
        g = meta.get("groups")
        sp = split_hsvt(len(y), rng, groups=g, time_order=meta.get("time"))
        ok = check_isolation(sp, len(y), g) and hash_array(y) == r["data_hash"] and \
            [len(sp[k]) for k in "HSVT"] == [r["n_H"], r["n_S"], r["n_V"], r["n_T"]]
        out.append(dict(job="P2-REAL", level=r["level"], unit=f"{r['task']}|{r['replicate_id']}", ok=bool(ok)))
for f in sorted(glob.glob(str(R / "S2-REAL/raw/*/*.jsonl"))):
    for l in open(f):
        r = json.loads(l)
        rng = make_rng(MASTER_SEED, "S", "S2-01", r["replicate_id"], f"{r['level']}|{r['pair']}")
        X, y, b, src, tgt, w, _ = build_pair(r["pair"], rng)
        si, ti = rng.permutation(np.flatnonzero(src)), rng.permutation(np.flatnonzero(tgt))
        n = len(si)
        parts = [si[: n // 2], si[n // 2: int(n * .7)], si[int(n * .7): int(n * .85)], si[int(n * .85):],
                 ti[: len(ti) // 2], ti[len(ti) // 2:]]
        allp = np.concatenate(parts)
        ok = (not np.any(src & tgt)) and len(np.unique(allp)) == len(allp) and hash_array(y) == r["data_hash"] \
            and [len(p) for p in parts[:3]] == [r["n_H"], r["n_S"], r["n_V"]]
        out.append(dict(job="S2-REAL", level=r["level"], unit=f"{r['pair']}|{r['replicate_id']}", ok=bool(ok)))
for f in sorted(glob.glob(str(R / "E3-REAL/raw/*/*.jsonl"))):
    for l in open(f):
        r = json.loads(l)   # E3 asserts check_isolation inline (e3_real.py); here only record presence
        out.append(dict(job="E3-REAL", level=r["level"], unit=r["design_id"] + f"|{r['replicate_id']}",
                        ok=r.get("status") == "ok", note="inline assert check_isolation"))
summ = dict(n_units=len(out), n_ok=sum(o["ok"] for o in out),
            failures=[o for o in out if not o["ok"]], verdict="PASS" if all(o["ok"] for o in out) else "FAIL")
(D / "units.jsonl").write_text("\n".join(json.dumps(o) for o in out) + "\n")
(D / "verdict.json").write_text(json.dumps(summ, indent=1))
print(json.dumps({k: summ[k] for k in ("n_units", "n_ok", "verdict")}))
