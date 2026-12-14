"""R0-REPRO case 3: 8 local D04-C units (M1-ms, seed 0) — cross-platform probe (descriptive)."""
import json, sys
from multiprocessing import get_context
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-C")); sys.path.insert(0, str(ROOT))
import sim_d04c as D
if __name__ == "__main__":
    U = [("syn", g, n, 0, "M1-ms") for g in D.GH for n in D.NS]
    with get_context("fork").Pool(2) as P, open(HERE / "raw/d04_local_probe.jsonl", "w") as f:
        for r in P.imap_unordered(D.unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
