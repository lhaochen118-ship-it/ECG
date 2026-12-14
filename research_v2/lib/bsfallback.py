"""Batch-size fallback (owner request 13-12): train with the LARGEST batch that fits, falling back on out-of-memory.

Ladder: full batch (n) first, then 8192, 4096, 2048, 1024, 512, 500, 450, 400, 350, 300, 256, 200, 128, 64, 32
(only sizes < n). The first size that trains without OOM is used and recorded in the result row (`batch_size`,
`bs_attempts`) so that every arm/seed of a comparison can be audited. Full batch is tried first, so whenever memory
allows, results are identical to plain full-batch training (no change of algorithm unless an OOM forces it).

A batch size chosen after an OOM changes the optimiser path; protocols that need identical training across arms must
either fix the batch size up front (probe once with `probe_max_batch`) or report the chosen size per row.
"""
from __future__ import annotations

import gc

LADDER = (8192, 4096, 2048, 1024, 512, 500, 450, 400, 350, 300, 256, 200, 128, 64, 32)


def ladder(n: int, start: int | None = None):
    top = n if start is None else min(n, start)
    return [top] + [b for b in LADDER if b < top]


def is_oom(e: BaseException) -> bool:
    if isinstance(e, MemoryError): return True
    try:
        import torch
        if isinstance(e, torch.cuda.OutOfMemoryError): return True
    except Exception:
        pass
    msg = str(e).lower()
    return isinstance(e, RuntimeError) and ("out of memory" in msg or "cuda error: out of memory" in msg
                                            or "can't allocate memory" in msg or "not enough memory" in msg)


def _free():
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available(): torch.cuda.empty_cache()
    except Exception:
        pass


def run_with_fallback(train_fn, n: int, start: int | None = None):
    """train_fn(batch_size) -> result. Returns (result, batch_size, attempts). Non-OOM errors propagate."""
    tried = []
    for bs in ladder(n, start):
        try:
            res = train_fn(bs)
            return res, bs, tried + [bs]
        except BaseException as e:  # noqa: BLE001
            if not is_oom(e): raise
            tried.append(bs); _free()
    raise MemoryError(f"no batch size in {tried} fits")


def probe_max_batch(step_fn, n: int, start: int | None = None):
    """step_fn(batch_size) runs ONE forward/backward step (no state kept). Returns the largest batch size that fits."""
    for bs in ladder(n, start):
        try:
            step_fn(bs); _free(); return bs
        except BaseException as e:  # noqa: BLE001
            if not is_oom(e): raise
            _free()
    raise MemoryError("no batch size fits")
