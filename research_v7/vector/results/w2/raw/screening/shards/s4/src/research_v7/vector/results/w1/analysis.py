"""Frozen W1 analysis: GATE_W1 = every registered unit present, no error, n_fail == 0."""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
NEED = [f"A0-{i:02d}" for i in range(1, 27)] + ["A0-26b", "REF"]


def main(level="full"):
    rows = {}
    for l in (D / "raw" / level / "rows.jsonl").read_text().splitlines():
        r = json.loads(l)
        rows[r["unit"]["unit_id"]] = r
    tab, ok = {}, True
    for t in NEED:
        r = rows.get(t)
        good = r is not None and r["err"] is None and r["out"]["n_fail"] == 0
        ok &= good
        tab[t] = dict(pass_=good, n_checks=r and r["out"] and r["out"]["n_checks"],
                      n_fail=r and r["out"] and r["out"]["n_fail"], err=r and r["err"],
                      extra={k: v for k, v in (r["out"] or {}).items()
                             if k not in ("n_checks", "n_fail", "details", "ref_stdout")} if r else None)
    out = dict(level=level, verdict="PASS" if ok else "FAIL", tests=tab,
               n_pass=sum(v["pass_"] for v in tab.values()), n=len(NEED))
    (D / f"summary_{level}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(out["verdict"], out["n_pass"], "/", out["n"])


if __name__ == "__main__":
    main(*sys.argv[1:])
