"""Kaggle entry for D02-S (TabPFN-3.5 on RTX PRO 6000, offline): smoke then full, one platform."""
import glob, os, subprocess, sys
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
tabpfn_env.update(RV1_DEVICE="cuda", OMP_NUM_THREADS="4", RV1_THREADS="4")
for ph in ("smoke", "full"):
    r = subprocess.run([sys.executable, "research_v1/jobs/D02-S/sim_d02.py", ph, "--workers", "1" if ph == "smoke" else "3",
                        "--out", OUT], env=tabpfn_env)
    print("RV1_D02", ph, r.returncode, flush=True)
print("RV1_D02_DONE", flush=True)
