"""R0-REPRO case 2 on Kaggle: D04-C synth (640 units) on the original platform."""
import os, subprocess, sys
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
os.makedirs("/kaggle/working/out", exist_ok=True)
open("/kaggle/working/out/pip_freeze.txt", "w").write(
    subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout)
r = subprocess.run([sys.executable, "research_v1/jobs/D04-C/sim_d04c.py", "synth", "--workers", str(max(1, os.cpu_count() - 2)),
                    "--out", "/kaggle/working/out"], env=env)
print("RV2_R0_D04", r.returncode, flush=True)
