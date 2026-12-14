"""Kaggle entry for D10-S null phase (CPU-bound; RTX kernel used for its 48 CPUs, no GPU code). Offline.
All arms of the comparison run in this one process pool on the same platform (G0-C finding 1)."""
import os, subprocess, sys
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
           RV1_OUT="/kaggle/working/out")
os.makedirs("/kaggle/working/out", exist_ok=True)
open("/kaggle/working/out/pip_freeze.txt", "w").write(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
r = subprocess.run([sys.executable, "research_v1/jobs/D10-S/sim_d10.py", "null", "--workers", str(max(1, os.cpu_count() - 2))], env=env)
print("RV1_D10_DONE", r.returncode, flush=True)
