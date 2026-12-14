"""Kaggle entry for G0-C (RTX PRO 6000 + 48 CPU, offline). Mounts private datasets ecg-rv1-core (wheels, TabICL
weights, screen-partition parquet) and ecg-rv1-tabpfn35. Runs, concurrently:
  GPU process: tabicl, tabpfn35, realmlp (device cuda, 1 worker)
  CPU process: lightgbm, xgboost, catboost, memory, egc (+egc_refit row)  (CPU workers, 1 thread each)
plus the G0-A-06 GPU equivalence check (TFMMemory batched vs stock TabICL on CUDA, rel tol 1e-3).
Outputs under $RV1_OUT: gpu/, cpu/, env/pip_freeze.txt, env/g0a06_gpu.json.
"""
import glob, json, os, subprocess, sys

OUT = os.environ.get("RV1_OUT", "/kaggle/working/out")
os.makedirs(f"{OUT}/env", exist_ok=True)


def find(pattern):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    return hits[0] if hits else None


wheels = os.path.dirname(find("tabicl-*.whl"))
data = os.path.dirname(find("diamonds.parquet"))
w_icl = os.path.dirname(find("tabicl-regressor-v2-20260212.ckpt"))
w_pfn = os.path.dirname(find("tabpfn-v3.5-20260909.safetensors") or "/nonexistent/x")
print("assets", wheels, data, w_icl, w_pfn, flush=True)
pk = [os.path.basename(p).split("-")[0] for p in glob.glob(f"{wheels}/*.whl")]
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-index", "--find-links", wheels,
                    "tabicl", "pytabkit", "tabpfn"], capture_output=True, text=True)
print("pip rc", r.returncode, r.stderr[-1500:], flush=True)
ov = "/kaggle/working/sk19"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-index", "--no-deps", "--target", ov,
                "--find-links", wheels, "scikit-learn==1.9.1"], capture_output=True, text=True)
open(f"{OUT}/env/pip_freeze.txt", "w").write(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
env = dict(os.environ, RV1_DATA_DIR=data, ECG_ASSETS=w_icl, RV1_WEIGHTS=w_pfn,
           RV1_MANIFEST=os.path.join(os.getcwd(), "research_v1/jobs/G0-D/dataset_manifest.csv"))
if not os.path.exists(env["RV1_MANIFEST"]):
    print("RV1_FATAL manifest missing", env["RV1_MANIFEST"], flush=True); sys.exit(4)
chk = subprocess.run([sys.executable, "-c", "import tabpfn"], env=env, capture_output=True, text=True)
tabpfn_env = dict(env) if chk.returncode == 0 else dict(env, PYTHONPATH=ov + ":" + env.get("PYTHONPATH", ""))
print("tabpfn import with stock sklearn:", chk.returncode == 0, chk.stderr[-300:], flush=True)

# G0-A-06 on GPU
g = subprocess.run([sys.executable, "-c", r'''
import json, numpy as np
from ecl.memory_tfm import TFMMemory
res = []
for n, d, m, seed in [(120, 4, 3, 0), (300, 7, 2, 1), (2000, 10, 4, 2)]:
    rng = np.random.default_rng(seed); X = rng.normal(size=(n, d)); Xq = rng.normal(size=(200, d))
    R = np.column_stack([np.sin(X[:, j % d]) + 0.2 * rng.normal(size=n) for j in range(m)])
    mem = TFMMemory(X, backend="tabicl", seed=seed, n_estimators=4, device="cuda")
    B = mem.predict_residual(Xq, R)
    for j in range(m):
        s = np.asarray(mem.stock_predict(Xq, R[:, j]), float)
        res.append(dict(n=n, j=j, max_abs=float(np.max(np.abs(B[:, j] - s))), scale=float(np.max(np.abs(s)))))
ok = all(r["max_abs"] <= 1e-3 * max(1.0, r["scale"]) for r in res)
print(json.dumps(dict(ok=ok, tol_rel=1e-3, cases=res)))
'''], env=env, capture_output=True, text=True)
open(f"{OUT}/env/g0a06_gpu.json", "w").write(g.stdout[-20000:] or json.dumps(dict(error=g.stderr[-3000:])))
print("G0-A-06 GPU:", g.stdout[-300:], g.stderr[-500:], flush=True)

tasks = sys.argv[1] if len(sys.argv) > 1 else ""
run = [sys.executable, "research_v1/jobs/G0-C/run_g0c.py", "--tasks", tasks]
cpu = subprocess.Popen(run + ["--models", "lightgbm,xgboost,catboost,memory,egc", "--workers", "40",
                              "--out", f"{OUT}/cpu"], env=dict(env, RV1_THREADS="1", RV1_DEVICE="cpu"),
                       stdout=open(f"{OUT}/cpu.log", "w"), stderr=subprocess.STDOUT)
for model, e in (("tabicl", env), ("realmlp", env), ("tabpfn35", tabpfn_env)):
    subprocess.call(run + ["--models", model, "--workers", "1", "--out", f"{OUT}/gpu"],
                    env=dict(e, RV1_THREADS="6", RV1_DEVICE="cuda"),
                    stdout=open(f"{OUT}/gpu_{model}.log", "w"), stderr=subprocess.STDOUT)
cpu.wait()
print("RV1_G0C_DONE", flush=True)
