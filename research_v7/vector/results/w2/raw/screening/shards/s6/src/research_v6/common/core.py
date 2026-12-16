"""V6 harness: re-uses the V5 harness (seeds, exact CP, hashing, raw writer, process pools) with a new master seed."""
from __future__ import annotations

from research_v5.common.core import (ROOT, RawWriter, RoutedWriter, code_sha, cp_lower, cp_upper,  # noqa: F401
                                     hash_array, hash_model, make_rng as _mk, peak_mb, provenance, run_chunks,
                                     run_units, seed_of, sha256_file)

MASTER_SEED = 61_000_000      # V6.0, registered in research_v6/protocol/global_config.json


def make_rng(test_id, replicate_id, extra=""):
    return _mk(MASTER_SEED, "SABER", test_id, replicate_id, extra)


def progress(done, total, label=""):
    """Single-line % bar (user rule D-028: only progress on screen)."""
    pct = 100.0 * done / max(total, 1)
    bar = "#" * int(pct // 5) + "-" * (20 - int(pct // 5))
    print(f"\r[{bar}] {pct:5.1f}% {label}", end="", flush=True)
