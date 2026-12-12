"""Orchestrator policy test against a fake Kaggle CLI (T3: run the orchestrator on a mock before a real start)."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "ops"))


@pytest.fixture
def kq(tmp_path, monkeypatch):
    acc = tmp_path / "acc.tsv"
    acc.write_text("userA\ttokA\tCPU+GPU\tprimary\nuserB\ttokB\tCPU+GPU\tprimary\n")
    monkeypatch.setenv("ECG_ACC_FILE", str(acc))
    monkeypatch.setenv("ECG_WORK", str(tmp_path / "work"))
    import importlib
    import kq as m
    m = importlib.reload(m)
    m.ANON_STATE = str(tmp_path / "anon.json")
    m.GAP = 0
    m.SYNC_EVERY = 1e9
    return m


def fake(kernels):
    def kg(token, *args, timeout=180):
        cmd = args[1]
        if cmd == "push":
            meta = json.load(open(os.path.join(args[3], "kernel-metadata.json")))
            kernels[meta["id"]] = dict(meta=meta, status="QUEUED", tok=token)
            return 0, "Kernel version 1 successfully pushed."
        if cmd == "status":
            return 0, f'{args[2]} has status "KernelWorkerStatus.{kernels[args[2]]["status"]}"'
        if cmd == "delete":
            kernels.pop(args[3])
            return 0, "deleted"
        if cmd == "output":
            out = os.path.join(args[4], "out")
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, "rows.jsonl"), "w").write('{"a": 1}\n')
            json.dump(dict(failed=0, remaining=[]), open(os.path.join(out, "meta.json"), "w"))
            open(os.path.join(args[4], "x.log"), "w").write(f"ECG_DONE owner {args[2]}\nECG_EXIT 0\n")
            return 0, "ok"
        if cmd == "list":
            return 0, "ref,title\n"
        return 0, ""
    return kg


def test_fill_first_rtx_meta_and_lifecycle(kq, tmp_path):
    kernels = {}
    kq.kg = fake(kernels)
    plan = [dict(id=f"J0.CPU-x{i}", kind="cpu", cfg=dict(job="J0.CPU"), nomerge=True) for i in range(6)]
    plan += [dict(id="J0.GPU-s0of1", kind="gpu", cfg=dict(job="J0.GPU"), nomerge=True)]
    accs = kq.accounts()
    st = kq.State()
    kq.cycle(plan, accs, st)
    owners = [k.split("/")[0] for k in kernels]
    assert owners.count("userA") == 6 and owners.count("userB") == 1     # 5 CPU + 1 GPU on A, 6th CPU -> B
    g = kernels["userA/ecg-j0-gpu-s0of1"]["meta"]
    assert g["machine_shape"] == "NvidiaRtxPro6000" and g["competition_sources"] == ["generalist-gaming-agent"]
    assert g["enable_internet"] is False and g["enable_gpu"] is True
    for k in kernels.values():
        k["status"] = "COMPLETE"
    kq.cycle(plan, accs, st)
    assert all(st.job(j["id"])["status"] == "DONE" for j in plan)
    anon = open(kq.ANON_STATE).read()
    assert "userA" not in anon and "userB" not in anon and "tokA" not in anon


def test_queued_timeout_cancels_only_queued_and_moves(kq):
    kernels = {}
    kq.kg = fake(kernels)
    plan = [dict(id="J0.CPU-y", kind="cpu", cfg=dict(job="J0.CPU"), nomerge=True)]
    accs = kq.accounts()
    st = kq.State()
    kq.cycle(plan, accs, st)
    st.job("J0.CPU-y")["pushed_at"] -= 26 * 60
    kq.cycle(plan, accs, st)                  # cancelled on A (cpu_bad), re-pushed on B in the same cycle
    assert st.acc("e01")["cpu_bad"] and "userB/ecg-j0-cpu-y" in kernels and "userA/ecg-j0-cpu-y" not in kernels


def test_running_is_never_cancelled(kq):
    kernels = {}
    kq.kg = fake(kernels)
    plan = [dict(id="J0.GPU-z", kind="gpu", cfg=dict(job="J0.GPU"), nomerge=True)]
    accs = kq.accounts()
    st = kq.State()
    kq.cycle(plan, accs, st)
    kernels["userA/ecg-j0-gpu-z"]["status"] = "RUNNING"
    st.job("J0.GPU-z")["pushed_at"] -= 3 * 3600
    kq.cycle(plan, accs, st)
    assert "userA/ecg-j0-gpu-z" in kernels and st.job("J0.GPU-z")["status"] == "RUNNING"


def test_code_failure_is_not_repushed(kq):
    kernels = {}
    base = fake(kernels)

    def kg(token, *args, timeout=180):
        if args[1] == "output":
            open(os.path.join(args[4], "x.log"), "w").write("ECG_START\nTraceback (most recent call last):\nECG_EXIT 1\n")
            return 0, "ok"
        return base(token, *args, timeout=timeout)
    kq.kg = kg
    plan = [dict(id="J0.CPU-w", kind="cpu", cfg=dict(job="J0.CPU"), nomerge=True)]
    accs = kq.accounts()
    st = kq.State()
    kq.cycle(plan, accs, st)
    kernels["userA/ecg-j0-cpu-w"]["status"] = "ERROR"
    kq.cycle(plan, accs, st)
    assert st.job("J0.CPU-w")["status"] == "NEEDS_FIX"
    n = len(kernels)
    kq.cycle(plan, accs, st)
    assert len(kernels) == n
