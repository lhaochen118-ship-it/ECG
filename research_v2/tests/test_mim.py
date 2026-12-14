"""S0: R0 in research_v2/lib/mim.py is bit-identical to the frozen D04-C M1-ms; batch-size fallback works."""
import sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from research_v2.lib import bsfallback as BF


def test_fallback_picks_largest_fitting():
    calls = []
    def train(bs):
        calls.append(bs)
        if bs > 450: raise RuntimeError("CUDA out of memory. Tried to allocate")
        return "ok"
    res, bs, tried = BF.run_with_fallback(train, 5000)
    assert (res, bs) == ("ok", 450) and calls[:4] == [5000, 4096, 2048, 1024] and 512 in calls and 500 in calls


def test_fallback_full_batch_first_and_non_oom_propagates():
    assert BF.run_with_fallback(lambda b: b, 300)[1] == 300
    with pytest.raises(ValueError):
        BF.run_with_fallback(lambda b: (_ for _ in ()).throw(ValueError("x")), 100)


def test_r0_bit_identical_to_d04c():
    sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-C"))
    import sim_d04c as C
    from research_v2.lib import mim
    rng = np.random.default_rng(0); x = rng.normal(size=(240, 6)); y = np.cos(x[:, 0]) + .3 * rng.normal(size=240)
    xt = rng.normal(size=(50, 6))
    p0, v0, B0, r0 = C.m1ms(x, y, False, 3)
    out = mim.fit_variant("R0", x, y, 3)
    assert out["rank"] == r0 and out["val"] == v0 and np.array_equal(out["B"], B0)
    assert np.array_equal(out["predict"](xt), p0(xt)) and out["batch_size"] == 240


@pytest.mark.parametrize("v", ["R1", "R2", "R3", "R4"])
def test_variants_run(v):
    from research_v2.lib import mim
    rng = np.random.default_rng(1); x = rng.standard_t(3, size=(200, 5)); y = np.tanh(x[:, 0]) + .2 * rng.normal(size=200)
    out = mim.fit_variant(v, x, y, 0)
    p = out["predict"](x)
    assert np.all(np.isfinite(p)) and out["B"].shape[0] == 5
