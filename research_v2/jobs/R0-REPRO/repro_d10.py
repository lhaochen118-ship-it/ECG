"""R0-REPRO case 1: re-run D10-C C05 + C04 locally and compare with research_v1/jobs/D10-C/raw/full.jsonl."""
import json, sys, time
from multiprocessing import get_context
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research_v1/jobs/D10-C")); sys.path.insert(0, str(ROOT))
import sim_d10c as D

DES = ["C05_N05_1to50", "C04_dup_imb"]
if __name__ == "__main__":
    out = HERE / "raw/d10_repro.jsonl"; out.parent.mkdir(exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(out)} if out.exists() else set()
    U = [u for u in [(d, r) for d in DES for r in range(2000)] if u not in done]
    print("units", len(U), flush=True)
    with get_context("fork").Pool(4) as P, open(out, "a") as f:
        for i, r in enumerate(P.imap_unordered(D.unit, U, chunksize=4)):
            f.write(json.dumps(r) + "\n"); f.flush()
            if i % 1000 == 0: print(i, time.strftime("%H:%M:%S"), flush=True)
