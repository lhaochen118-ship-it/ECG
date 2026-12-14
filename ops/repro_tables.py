"""J3.3 part B: regenerate every results/<job>/status.json from the committed raw rows in a CLEAN clone of HEAD and
compare with the committed tables. Writes results/J3.3/tables.json. Usage: python ops/repro_tables.py"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ("result", "complete", "n_sig_worse", "n_sig_better", "n_failures", "primary_method")
SKIP = {"J3.3"}


def main():
    jobs = sorted(d for d in os.listdir(os.path.join(ROOT, "results"))
                  if os.path.exists(os.path.join(ROOT, "results", d, "status.json")) and d not in SKIP)
    head = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    out = dict(head=head, jobs={})
    with tempfile.TemporaryDirectory() as tmp:
        clone = os.path.join(tmp, "ECG")
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", ROOT, clone], check=True)
        for j in jobs:
            old = json.load(open(os.path.join(ROOT, "results", j, "status.json")))
            p = subprocess.run([sys.executable, "ops/merge.py", j], cwd=clone, capture_output=True, text=True,
                               env=dict(os.environ, PYTHONPATH=clone))
            f = os.path.join(clone, "results", j, "status.json")
            new = json.load(open(f)) if os.path.exists(f) else {}
            diff = {k: (old.get(k), new.get(k)) for k in KEYS if old.get(k) != new.get(k)}
            out["jobs"][j] = dict(identical=not diff and p.returncode == 0, diff=diff, rc=p.returncode,
                                  stderr=p.stderr[-300:] if p.returncode else "")
    out["all_identical"] = all(v["identical"] for v in out["jobs"].values())
    os.makedirs(os.path.join(ROOT, "results", "J3.3"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "results", "J3.3", "tables.json"), "w"), indent=1, default=str)
    print("tables:", sum(v["identical"] for v in out["jobs"].values()), "/", len(out["jobs"]), "identical")
    for j, v in out["jobs"].items():
        if not v["identical"]:
            print(" ", j, v["diff"], v["stderr"][-150:])


if __name__ == "__main__":
    main()
