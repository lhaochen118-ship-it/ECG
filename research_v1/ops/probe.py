"""Kaggle probe: hardware, torch/CUDA, internet reachability (pypi, huggingface). No data, no secrets."""
import json, os, subprocess, sys, urllib.request
info = dict(cpus=os.cpu_count(), python=sys.version.split()[0])
try:
    info["mem_gb"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 1)
except Exception:
    pass
try:
    import torch
    info.update(torch=torch.__version__, cuda=torch.cuda.is_available(),
                gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
except Exception as e:
    info["torch"] = repr(e)
for name, url in [("pypi", "https://pypi.org/simple/tabicl/"), ("hf", "https://huggingface.co/api/models/jingang/TabICL")]:
    try:
        info[name] = urllib.request.urlopen(url, timeout=20).status
    except Exception as e:
        info[name] = repr(e)[:120]
print("RV1_PROBE", json.dumps(info), flush=True)
os.makedirs(os.environ.get("RV1_OUT", "out"), exist_ok=True)
json.dump(info, open(os.path.join(os.environ.get("RV1_OUT", "out"), "probe.json"), "w"))
