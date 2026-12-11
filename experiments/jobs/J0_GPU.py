"""J0.GPU — platform probe (QR-A01, QL-A19): proves an account starts the requested machine and reports what the
image offers (GPU, torch/CUDA, sklearn, TFM packages) before real GPU jobs are pushed. One unit, ~seconds."""
import importlib
import os
import platform
import subprocess


def units(cfg):
    return [dict(uid="probe", est_s=5.0)]


def run(u):
    row = dict(python=platform.python_version(), cpu=os.cpu_count())
    try:
        row["nvidia_smi"] = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                                            "--format=csv,noheader"], capture_output=True, text=True,
                                           timeout=60).stdout.strip()
    except Exception as e:
        row["nvidia_smi"] = f"ERR {e}"
    for m in ("numpy", "scipy", "sklearn", "torch", "tabpfn", "tabicl", "pandas", "huggingface_hub"):
        try:
            row[m] = importlib.import_module(m).__version__
        except Exception as e:
            row[m] = f"missing ({type(e).__name__})"
    try:
        import torch
        row["cuda"] = torch.cuda.is_available()
        if row["cuda"]:
            row["cuda_name"] = torch.cuda.get_device_name(0)
            row["cuda_mem_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
            row["bf16"] = torch.cuda.is_bf16_supported()
    except Exception as e:
        row["cuda"] = f"ERR {e}"
    try:
        with open("/proc/meminfo") as fh:
            row["mem_total_kb"] = int(fh.readline().split()[1])
    except Exception:
        pass
    return [row]


def reduce(rows, cfg):
    return dict(result="INFO", rows=rows)
