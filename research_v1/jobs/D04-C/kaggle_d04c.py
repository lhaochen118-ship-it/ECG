"""Kaggle entry for D04-C (smoke then full) (CPU-bound, offline; one platform for all arms)."""
import os, subprocess, sys
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
os.makedirs("/kaggle/working/out", exist_ok=True)
open("/kaggle/working/out/pip_freeze.txt", "w").write(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
for ph in ("smoke", "synth"):
    r = subprocess.run([sys.executable, "research_v1/jobs/D04-C/sim_d04c.py", ph, "--workers", str(max(1, os.cpu_count() - 2)),
                        "--out", "/kaggle/working/out"], env=env)
    print("RV1_D04C", ph, r.returncode, flush=True)
print("RV1_D04C_DONE", flush=True)
