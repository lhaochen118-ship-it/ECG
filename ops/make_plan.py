"""make_plan: registry jobs -> ops/plan.json for kq.py. One entry per Kaggle session (shard).

Fields: id (kernel slug source), kind cpu|gpu, cfg (runner config), deps (plan ids that must be DONE), gates
([{"job": "J1.2"}] results/<job>/status.json must PASS), spec (may run before its gates are known; accepted only if
they later PASS with the same defaults hash, D-003), prio (0 = critical path first), est_h, acc (pin to an alias),
datasets (Kaggle dataset refs, offline assets), pip (offline wheels), hold (not pushed).
Shard count rule: n_shards = ceil(est CPU-h / 1.5 h) so a CPU shard ends in ~25 min on 4 vCPU (several short
sessions refill faster than one long one and lose less on a failure; HMM-OPS-44), capped by the unit count.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from experiments.runner import job_module  # noqa: E402


def shards(job, kind="cpu", gates=(), spec=False, prio=5, n_shards=None, job_cfg=None, workers=None, **kw):
    units = job_module(job).units(job_cfg or {})
    est_h = sum(u.get("est_s", 1) for u in units) / 3600
    n = n_shards or max(1, min(len(units), math.ceil(est_h / 1.5)))
    out = []
    for k in range(n):
        cfg = dict(job=job, shard=k, n_shards=n, budget_h=11.0)
        if job_cfg:
            cfg["job_cfg"] = job_cfg
        if workers:
            cfg["workers"] = workers
        out.append(dict(id=f"{job}-s{k}of{n}", kind=kind, cfg=cfg,
                        gates=[dict(job=g) for g in gates], spec=spec, prio=prio, est_h=round(est_h / n, 3), **kw))
    return out


def plan_now():
    p = []
    # RTX probes (QL-A51); e01/e02 never got a GPU (NO_GPU x4-6, TIER-COOL) -> dropped 2026-12-12 so the loop can end
    p += shards("J0.GPU", kind="gpu", prio=0, acc="e01", nomerge=True)          # e01/e02 -> T4 (owner)
    for a in ("e02", "e03"):
        p += [dict(j, id=f"J0.GPU-{a}") for j in
              shards("J0.GPU", kind="gpu", prio=0, acc=a, nomerge=True)]
    for a in ("e04", "e05", "e06", "e07"):                                                 # new accounts 2026-12-12
        p += [dict(j, id=f"J0.GPU-{a}") for j in shards("J0.GPU", kind="gpu", prio=0, acc=a, nomerge=True)]
    for a in ("e02", "e03"):
        p += [dict(j, id=f"J0.CPU-{a}") for j in shards("J0.CPU", prio=0, acc=a, nomerge=True)]   # CPU queue probes (QR-A01)
    p += [dict(j, drop=True) for j in shards("J1.5", gates=["J1.2"], prio=1, n_shards=2)]   # done locally (D-009)
    # J2.0 on CPU (plan: "or ~10 CPU-h with n <= 3000") while RTX is unavailable (NO_GPU on e01/e02, QL-A51);
    # speculative w.r.t. G1c (D-003): the integration test does not depend on the J1.5 outcome.
    p += [dict(j, id=j["id"].replace("J2.0", "J2.0cpu")) for j in
          shards("J2.0", gates=["J1.5"], spec=True, prio=1, n_shards=3, workers=1, pip=["tabicl==2.2.1"],
                 job_cfg=dict(memories=["tabicl-v2"], device="cpu", max_train=3000), nomerge=True)]
    # CPU jobs that do not wait for G1c/G2 (cheap; reduce criteria of J2.7 / J3.1 are settled before reading, STATE.md)
    p += [dict(j, id=j["id"].replace("J2.0", "J2.0gpu")) for j in                       # G1d on RTX (e03 has it)
          shards("J2.0", kind="gpu", gates=["J1.5"], prio=0, n_shards=1, workers=1, acc="e03",
                 datasets=["@ASSETS"], pip=["tabicl==2.2.1"], job_cfg=dict(device="cuda"))]
    p += shards("J2.2", gates=["J1.5"], spec=True, prio=2, n_shards=2)
    p += shards("J2.3", gates=["J1.5"], spec=True, prio=3)
    # G2 / G3 on RTX (48 vCPU, 95 GB): 6 workers x 8 BLAS threads share the GPU; spec on G1d (D-003), after J2.2
    # (defaults may change via J2.2, I6). J3.2 runs concurrently, accepted only if G2 PASSes with the same hash.
    j22 = ["J2.2-s0of2", "J2.2-s1of2"]
    gkw = dict(kind="gpu", gates=["J2.0"], spec=True, deps=j22, workers=6, acc="e03", datasets=["@ASSETS"],
               pip=["tabicl==2.2.1"])
    p += [dict(j, cfg=dict(j["cfg"], threads=8)) for j in
          shards("J2.1", prio=0, n_shards=2, job_cfg=dict(list="dev", device="cuda"), **gkw)]
    p += [dict(j, cfg=dict(j["cfg"], threads=8)) for j in
          shards("J3.2", prio=1, n_shards=2, job_cfg=dict(list="holdout", device="cuda"), **gkw)]
    # J2.8 scalability (H20): kernel units on Kaggle CPU (1 worker = clean timings, n=20000 needs ~16 GB; 4 BLAS
    # threads), TFM units on RTX after G2/G3 shards. J2.4 runs locally (D-001: ~7 min on 4 vCPU).
    p += [dict(j, id=j["id"].replace("J2.8", "J2.8cpu"), cfg=dict(j["cfg"], threads=4)) for j in
          shards("J2.8", gates=["J1.5"], spec=True, prio=2, n_shards=2, workers=1, job_cfg=dict(device="cpu"))]
    p += [dict(j, id=j["id"].replace("J2.8", "J2.8gpu"), cfg=dict(j["cfg"], threads=8)) for j in
          shards("J2.8", kind="gpu", gates=["J1.5"], spec=True, prio=2, n_shards=1, workers=1, acc="e03",
                 datasets=["@ASSETS"], pip=["tabicl==2.2.1"], job_cfg=dict(device="cuda"))]
    # G1d FAILed (cost > 10x; D-013): pre-registered fail_action = kernel memory in J2.1 -> kernel arm on CPU
    for job, lst in (("J2.1", "dev"), ("J3.2", "holdout")):
        p += [dict(j, id=j["id"].replace(job, job + "k"), cfg=dict(j["cfg"], threads=4)) for j in
              shards(job, gates=["J2.0"], spec=True, deps=j22, prio=1, n_shards=3, workers=1, datasets=["@ASSETS"],
                     job_cfg=dict(list=lst, arm="kernel", device="cpu"))]
    # after G2/G3 FAIL (D-014/D-015): J3.4 failure analysis + H20 exploratory scale-up, both on RTX e03
    gx = dict(kind="gpu", acc="e03", datasets=["@ASSETS"], pip=["tabicl==2.2.1"])
    p += [dict(j, cfg=dict(j["cfg"], threads=8)) for j in
          shards("J3.4", prio=0, n_shards=1, workers=6, job_cfg=dict(device="cuda"), **gx)]
    p += [dict(j, cfg=dict(j["cfg"], threads=16)) for j in
          shards("J2.8x", prio=0, n_shards=1, workers=1, job_cfg=dict(threads=16), **gx)]
    # D-016 (J3.3 data: the OpenML npz ride in the @ASSETS dataset, too big for the script): EGC-TFMc (stock-classifier logit memory) on the binary frozen sets + J3.3 reproduction reruns (RTX e03)
    p += [dict(j, cfg=dict(j["cfg"], threads=8)) for j in
          shards("J2.1c", prio=0, n_shards=1, workers=6, job_cfg=dict(device="cuda"), **gx)]
    p += [dict(j, cfg=dict(j["cfg"], threads=8)) for j in
          shards("J3.3", prio=1, n_shards=1, workers=4, data=[],
                 **dict(gx, acc=None, rtx_verified=True))]                 # any RTX-verified account (owner)
    # owner 2026-12-12: race J3.3 on the RTX accounts e04-e07 too (first DONE wins; the rest are dropped; nomerge ->
    # merge.py J3.3 is run by hand on the winner's raw dir only)
    # e02 T4 probe DONE 08:40 -> e02 (T4) races too; rule locked before any result: first DONE wins, whatever the GPU
    for a in ("e02", "e04", "e05", "e06", "e07"):
        p += [dict(j, id=f"J3.3-s0of1-{a}", cfg=dict(j["cfg"], threads=8), nomerge=True) for j in
              shards("J3.3", prio=1, n_shards=1, workers=4, data=[], **dict(gx, acc=a))]
    p += shards("J2.7", gates=["J1.2"], prio=3)
    p += shards("J3.1", gates=["J1.2"], prio=4, n_shards=2)
    p += shards("J3.5", gates=["J1.2"], prio=4)
    # D-017: J3.3-s0of1-e07 DONE first (09:01) -> drop every other J3.3 copy
    p = [dict(j, drop=True) if j["id"].startswith("J3.3-") and j["id"] != "J3.3-s0of1-e07" else j for j in p]
    # nothing GPU is left to run -> the still-QUEUED probes are dropped too (lets the loop end)
    p = [dict(j, drop=True) if j["id"].startswith("J0.GPU") and j["id"] not in ("J0.GPU-e02", "J0.GPU-e03") else j for j in p]
    return p


if __name__ == "__main__":
    plan = plan_now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "ops", "plan.json")
    json.dump(plan, open(out, "w"), indent=1)
    for j in plan:
        print(j["id"], j["kind"], j.get("acc", ""), j["est_h"])
