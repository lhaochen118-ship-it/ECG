"""Kaggle CPU entry for research_v3: pip openml, restore+verify data, run a job script.
usage: python research_v3/ops/kentry.py <slugs,comma> <script> [script args...]"""
import os, subprocess, sys
env = dict(os.environ, RV1_DATA_DIR="/kaggle/working/data/raw", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "openml==0.15.2"], capture_output=True, text=True)
print("pip openml rc", r.returncode, r.stderr[-400:], flush=True)
import glob, shutil
os.makedirs(env["RV1_DATA_DIR"], exist_ok=True)
for f in glob.glob("research_v3/seed_data/*.parquet"):   # locally verified files shipped in the bundle
    shutil.copy(f, env["RV1_DATA_DIR"])
if sys.argv[1] != "-" and subprocess.call([sys.executable, "research_v3/ops/restore_data.py", sys.argv[1]], env=env):
    print("ECG_JOB_FAILED data restore/verify", flush=True); sys.exit(4)
rc = subprocess.call([sys.executable] + sys.argv[2:], env=env)
print("ECG_EXIT", rc, flush=True); sys.exit(rc)
