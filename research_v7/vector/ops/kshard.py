"""kshard — run a VECTOR job as N CPU shards on Kaggle (research_v1/ops/kpush.py transport: tokens only in the secrets
TSV outside the repo, aliases only in logs, private kernels named ecg-*, internet off, no GPU: the workload is many
tiny conic programs + numpy, CPU-bound).

  python research_v7/vector/ops/kshard.py probe <alias>
  python research_v7/vector/ops/kshard.py push  <job> <module> <level> <N> <alias1,alias2,...>  (shard i -> alias i % A)
  python research_v7/vector/ops/kshard.py status <job> <level> <N> <aliases>
  python research_v7/vector/ops/kshard.py pull  <job> <level> <N> <aliases>     (merges into results/<job>/raw/<level>)
A full-level push requires the job lock to verify locally first; every shard re-verifies it inside the kernel.
"""
from __future__ import annotations

import base64
import glob
import io
import json
import os
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "research_v1", "ops"))
os.environ.setdefault("RV1_SECRETS", "/tmp/claude-0/s/019755782285/scratchpad/secrets/accounts.tsv")
import kpush  # noqa: E402

BUNDLE = ("research_v6/__init__.py", "research_v6/common/*.py", "research_v7/__init__.py", "research_v7/vector/**/*.py",
          "research_v7/vector/protocols/*.json", "research_v7/vector/protocols/MANIFEST.sha256",
          "research_v7/vector/results/*/protocol.md", "research_v7/vector/results/*/analysis.py",
          "research_v7/vector/results/*/LOCK.json", "research_v7/vector/reports/*.md")
EXCLUDE = ("reference_pkg",)


def bundle():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        seen = set()
        for g in BUNDLE:
            for f in sorted(glob.glob(os.path.join(ROOT, g), recursive=True)):
                rel = os.path.relpath(f, ROOT)
                if "__pycache__" in f or any(e in rel for e in EXCLUDE) or rel in seen:
                    continue
                seen.add(rel)
                tf.add(f, arcname=rel)
    return base64.b64encode(buf.getvalue()).decode()


BOOT = r'''# VECTOR shard bootstrap (research_v7/vector/ops/kshard.py)
import os, sys, base64, io, tarfile, subprocess, time
src = "/kaggle/working/src"; os.makedirs(src, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode(BUNDLE)), mode="r:gz").extractall(src, filter="data")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
env = dict(os.environ, PYTHONPATH=src, PYTHONHASHSEED="0")
print("CPUS", os.cpu_count(), flush=True)
r = subprocess.run([sys.executable, "-c", "import numpy, scipy, cvxpy; print('versions', numpy.__version__, scipy.__version__, cvxpy.__version__, cvxpy.installed_solvers())"], env=env, capture_output=True, text=True)
print(r.stdout, r.stderr[-800:], flush=True)
ARGS = __ARGS__
if ARGS:
    t = time.time()
    rc = subprocess.call([sys.executable, "-m", "research_v7.vector.experiments.run"] + ARGS +
                         ["--out", "/kaggle/working/out"], env=env, cwd=src)
    print("EXIT", rc, "wall", round(time.time() - t), flush=True)
    import shutil; shutil.rmtree(src, ignore_errors=True)   # code copy is in the repo: keep the output small
    sys.exit(rc)
'''


def _push(alias, slug, args):
    import re, tempfile
    acc = kpush.accounts()
    src = "BUNDLE = " + repr(bundle()) + "\n" + BOOT.replace("__ARGS__", repr(list(args)))
    assert len(src.encode()) < kpush.SCRIPT_LIMIT, len(src.encode())
    meta = {"id": f"{acc[alias]['user']}/{slug}", "title": slug, "code_file": "script.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": False, "enable_tpu": False,
            "enable_internet": False, "dataset_sources": [], "kernel_sources": [], "model_sources": [],
            "competition_sources": []}
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "script.py"), "w").write(src)
        json.dump(meta, open(os.path.join(d, "kernel-metadata.json"), "w"))
        rc, out = kpush.kg(alias, "kernels", "push", "-p", d)
    ok = "successfully pushed" in out.lower()
    print(json.dumps(dict(alias=alias, kernel=slug, pushed=ok)), "" if ok else out.strip()[-200:])
    return ok


def slug(job, level, i):
    return f"ecg-vec-{job}-{level}-s{i}"


def main():
    cmd = sys.argv[1]
    if cmd == "probe":
        _push(sys.argv[2], "ecg-vec-probe", [])
        return
    job, a2, a3 = sys.argv[2], sys.argv[3], sys.argv[4]
    if cmd == "push":
        module, level, N, al = a2, a3, int(sys.argv[5]), sys.argv[6].split(",")
        if level == "full":
            sys.path.insert(0, ROOT)
            from research_v7.vector.protocols.lock import verify
            ok, bad = verify(job)
            assert ok, bad
        for i in range(N):
            _push(al[i % len(al)], slug(job, level, i), [job, module, level, "--shard", f"{i}/{N}"])
        return
    level, N, al = a2, int(a3), sys.argv[5].split(",")
    for i in range(N):
        a, s = al[i % len(al)], slug(job, level, i)
        if cmd == "status":
            rc, out = kpush.kg(a, "kernels", "status", f"{kpush.accounts()[a]['user']}/{s}")
            print(i, a, out.strip().split('"')[-2] if '"' in out else out.strip()[-80:])
        elif cmd == "merge":
            pass
        elif cmd == "pull":
            dest = os.path.join(ROOT, "research_v7", "vector", "results", job, "raw", level, "shards", f"s{i}")
            os.makedirs(dest, exist_ok=True)
            if glob.glob(os.path.join(dest, "**", "rows.jsonl"), recursive=True):
                print(i, a, "already pulled")
                continue
            rc, out = kpush.kg(a, "kernels", "output", f"{kpush.accounts()[a]['user']}/{s}", "-p", dest,
                               "--file-pattern", r"^(out/.*|[^/]*\.log)$", timeout=900)   # skip the code copy
            import shutil
            shutil.rmtree(os.path.join(dest, "src"), ignore_errors=True)   # bundled code copy: already in the repo
            print(i, a, rc, out.strip()[-120:])
    if cmd in ("pull", "merge"):
        base = os.path.join(ROOT, "research_v7", "vector", "results", job, "raw", level)
        seen, lines, metas = set(), [], []
        for i in range(N):
            d = os.path.join(base, "shards", f"s{i}")
            for f in glob.glob(os.path.join(d, "**", "rows.jsonl"), recursive=True):
                for line in open(f).read().splitlines():
                    r = json.loads(line)
                    if r["err"] is None and r["unit"]["unit_id"] not in seen:
                        seen.add(r["unit"]["unit_id"])
                        lines.append(line)
            for f in glob.glob(os.path.join(d, "**", "run_meta.jsonl"), recursive=True):
                metas += open(f).read().splitlines()
        open(os.path.join(base, "rows.jsonl"), "w").write("\n".join(lines) + "\n")
        open(os.path.join(base, "run_meta.jsonl"), "w").write("\n".join(metas) + "\n")
        sys.path.insert(0, ROOT)
        import importlib
        mod = importlib.import_module("research_v7.vector.experiments." + json.loads(metas[0])["module"])
        want = {u["unit_id"] for u in mod.units(level)}
        print("merged", len(seen), "of", len(want), "missing", len(want - seen))


if __name__ == "__main__":
    main()
