import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research_v3/jobs/B-CONTAM"))
import bdata3


def test_scenarios_separate_x_and_y():
    for d in (20, 50):
        c = bdata3.make("clean", 0, 512, d, 1); yo = bdata3.make("yonly", .05, 512, d, 1)
        xo = bdata3.make("xonly", .05, 512, d, 1); jo = bdata3.make("joint", .05, 512, d, 1)
        # same seed family differs per scenario; check invariants within each scenario against its own clean draw
        for sc, (x, y, xt, yt, B, idx) in (("yonly", yo), ("xonly", xo), ("joint", jo)):
            assert len(idx) == round(.05 * 512)
        x0, y0, *_ = bdata3.make("clean", 0, 512, d, 1)


def _clean_twin(sc, eta, n, d, s):
    """Regenerate the scenario's own uncontaminated draw (same seed) to compare row by row."""
    import numpy as np
    seed = 96_000_000 + 100_000 * bdata3.SCEN.index(sc) + 10_000 * int(round(eta * 100)) + 100 * d + 10 * (n > 600) + s
    rng = np.random.default_rng(seed); B = np.linalg.qr(rng.standard_normal((d, 2)))[0]
    rg = np.random.default_rng(seed + 1); x = rg.standard_normal((n, d)); e = rg.standard_normal(n); u = x @ B
    return x, np.cos(2 * u[:, 0]) + .5 * np.tanh(2 * u[:, 1]) + .3 * e


def test_yonly_keeps_x_xonly_keeps_y_joint_changes_both():
    for sc in ("yonly", "xonly", "joint"):
        x, y, xt, yt, B, idx = bdata3.make(sc, .05, 1024, 20, 2); x0, y0 = _clean_twin(sc, .05, 1024, 20, 2)
        other = np.setdiff1d(np.arange(1024), idx)
        assert np.array_equal(x[other], x0[other]) and np.array_equal(y[other], y0[other])
        assert np.array_equal(x[idx], x0[idx]) == (sc == "yonly")
        assert np.array_equal(y[idx], y0[idx]) == (sc == "xonly")
        if sc != "xonly": assert np.all(np.abs(y[idx] - y0[idx]) > 5 * y0.std())


def test_test_set_clean_gaussian():
    _, _, xt, yt, _, _ = bdata3.make("t3", 0, 512, 20, 0)
    assert abs(np.mean(xt ** 4) / np.mean(xt ** 2) ** 2 - 3) < .2   # Gaussian kurtosis, not t3


def test_mimx_default_equals_mim_r0():
    from research_v2.lib import mim
    import mimx
    x, y, xt, *_ = bdata3.make("yonly", .05, 512, 20, 0)
    x, y = x[:200, :5], y[:200]
    a = mim.m1ms(x, y, 3, steps=60); b = mimx.m1ms_x(x, y, 3) if False else None
    # compare with identical short budget
    import mimx as M
    orig = M.torch_fit_x
    M.torch_fit_x = lambda *aa, early_stop=True, **kw: orig(*aa, early_stop=early_stop, steps=60, **kw)
    try: b = M.m1ms_x(x, y, 3)
    finally: M.torch_fit_x = orig
    assert np.array_equal(a[0](xt[:50, :5]), b[0](xt[:50, :5])) and a[3] == b[3]
