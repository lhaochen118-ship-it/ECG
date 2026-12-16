"""Frozen W0 analysis: GATE_W0 = every C0 unit ok, no error."""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent


def main(level="full"):
    rows = [json.loads(l) for l in (D / "raw" / level / "rows.jsonl").read_text().splitlines()]
    res = {r["unit"]["unit_id"]: (r["err"] is None and bool(r["out"]["ok"])) for r in rows}
    need = ["C0-01", "C0-02", "C0-03", "C0-04", "C0-05", "C0-06"]
    verdict = "PASS" if all(res.get(t) for t in need) else "FAIL"
    out = dict(level=level, results=res, verdict=verdict, n_pass=sum(map(bool, res.values())), n=len(need))
    (D / f"summary_{level}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(verdict, out["n_pass"], "/", len(need))


if __name__ == "__main__":
    main(*sys.argv[1:])
