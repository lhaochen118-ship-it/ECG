"""Kaggle CPU wrapper for B1/B2 (phase in argv[1]); 1 BLAS/torch thread per worker, workers = cpu_count."""
import os, subprocess, sys
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
os.makedirs("/kaggle/working/out", exist_ok=True)
open("/kaggle/working/out/pip_freeze.txt", "w").write(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
print("cpus", os.cpu_count(), flush=True)
r = subprocess.run([sys.executable, "research_v2/jobs/B1-ROBUST-SMOKE/sim_b.py", sys.argv[1], "--workers",
                    str(os.cpu_count()), "--out", "/kaggle/working/out"], env=env)
print("RV2_B", sys.argv[1], r.returncode, flush=True)
