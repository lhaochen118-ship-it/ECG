"""GPU probe kernel: report visible GPUs (name, memory) and exit. Used to learn which alias gets which machine shape."""
import json, os, subprocess
r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
gpus = [l.strip() for l in r.stdout.splitlines() if l.strip()]
os.makedirs(os.environ.get("RV1_OUT", "out"), exist_ok=True)
json.dump({"n_gpu": len(gpus), "gpus": gpus}, open(os.path.join(os.environ.get("RV1_OUT", "out"), "probe.json"), "w"))
print("PROBE", json.dumps(gpus), flush=True)
