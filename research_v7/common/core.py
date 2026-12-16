"""V7 harness: re-uses the V5/V6 harness with a new master seed (V7.0, research_v7/protocol/global_config.json)."""
from __future__ import annotations

from research_v5.common.core import (ROOT, RawWriter, cp_lower, cp_upper, hash_array, hash_model,  # noqa: F401
                                     make_rng as _mk, peak_mb, sha256_file)
from research_v6.common.core import progress  # noqa: F401

MASTER_SEED = 71_000_000


def make_rng(test_id, replicate_id, extra=""):
    return _mk(MASTER_SEED, "SABERX", test_id, replicate_id, extra)
