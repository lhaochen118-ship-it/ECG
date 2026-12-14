"""P0-01..P0-05 — Pareto IUT and predictable allocation contracts (V5.1 §5.1)."""
import itertools
import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ecl.evalue import log_threshold  # noqa: E402
from research_v5.common.core import make_rng  # noqa: E402
from research_v5.track_p.pareto import (BottleneckAllocator, allocate, iut_accept, prefix_states,  # noqa: E402
                                        sequential_reference, z_global, z_group)
from research_v5.track_p.streams import GroupDesign  # noqa: E402

LEVEL = os.environ.get("V5_LEVEL", "full")
N = {"smoke": 0, "screening": 1, "full": 2}[LEVEL]


def reps(a, b, c):
    return (a, b, c)[N]


def test_P0_01_iut_logic():
    for K in (2, 3, 4):
        for pat in itertools.product([False, True], repeat=K + 1):
            assert iut_accept(pat[0], pat[1:]) == all(pat)
    rng = make_rng(51_000_000, "P", "P0-01", 0)
    for _ in range(reps(100, 1000, 10_000)):
        K = int(rng.integers(1, 11))
        pat = rng.uniform(size=K + 1) < 0.8
        assert iut_accept(pat[0], pat[1:]) == bool(pat.all())


def test_P0_02_negative_margin_transform():
    B, eps = 1.0, 0.02
    z = z_group(np.array([-B]), eps, B)
    assert z[0] == pytest.approx(-1.0)
    rng = make_rng(51_000_000, "P", "P0-02", 0)
    D = rng.uniform(-B, B, reps(10, 10_000, 100_000))
    z = z_group(D, eps, B)
    assert np.all(z >= -1.0) and np.all(np.isfinite(z))
    assert np.allclose(z, (D + eps) / (B - eps))
    zg = z_global(D, 0.05, B)
    assert np.all(zg >= -1.0)
    with pytest.raises(ValueError):
        z_group(D, 1.0, 1.0)                  # B_P must exceed epsilon
    with pytest.raises(ValueError):
        z_group(D, 1.5, 1.0)


def _design(K=2):
    return GroupDesign(prev=np.full(K, 1.0 / K), mu=np.linspace(-0.1, 0.3, K), scale=None)


def test_P0_03_global_stream_is_population_iid():
    """The global stream draws group membership with the population prevalences (never the allocation's oversampling)
    and its mean matches sum_g prev_g mu_g."""
    des = GroupDesign(prev=np.array([0.9, 0.1]), mu=np.array([0.2, -0.6]), scale=None)
    nsim = reps(20, 1000, 5000)
    g_counts, means = [], []
    for s in range(nsim):
        rng = make_rng(51_000_000, "P", "P0-03", s)
        D, g = des.global_stream(rng, 200)
        g_counts.append(np.mean(g == 1))
        means.append(D.mean())
    se = np.sqrt(0.1 * 0.9 / (200 * nsim))
    assert abs(np.mean(g_counts) - 0.1) < 5 * se
    target = 0.9 * 0.2 + 0.1 * -0.6
    assert abs(np.mean(means) - target) < 5 * np.std(means) / np.sqrt(nsim)


def test_P0_04_group_conditional_streams():
    des = GroupDesign(prev=np.array([0.98, 0.02]), mu=np.array([0.3, -0.4]), scale=np.array([0.5, 0.6]))
    nsim = reps(20, 1000, 5000)
    m = np.zeros((nsim, 2))
    for s in range(nsim):
        rng = make_rng(51_000_000, "P", "P0-04", s)
        for g in range(2):
            D = des.group_stream(rng, g, 20)
            assert np.all(np.abs(D) <= 1.0 + 1e-12)
            m[s, g] = D.mean()
    for g in range(2):                     # conditional law of group g regardless of its prevalence
        assert abs(m[:, g].mean() - des.mu[g]) < 5 * m[:, g].std() / np.sqrt(nsim)
    # independence across replicate streams: lag-1 correlation of replicate means ~ 0
    r = np.corrcoef(m[:-1, 0], m[1:, 0])[0, 1]
    assert abs(r) < 5 / np.sqrt(nsim)


def test_P0_05_predictable_allocation():
    alpha, m0, cap, g_floor = 0.05, 20, 400, 1e-3
    n_dec, checked = 0, 0
    target = reps(1, 10_000, 100_000)
    s = 0
    while n_dec < target:
        rng = make_rng(51_000_000, "P", "P0-05", s)
        s += 1
        K = int(rng.integers(2, 6))
        mu = rng.uniform(0.0, 0.3, K)
        streams = [np.where(rng.uniform(size=cap) < (1 + m) / 2, 1.0, -1.0) for m in mu]
        zs = [z_group(x, 0.02, 1.0) for x in streams]
        states = [prefix_states(z) for z in zs]
        log = []
        fast = allocate(states, "adaptive_bottleneck", alpha, m0, cap, 10 ** 9, g_floor, log=log)
        ref = sequential_reference([list(z) for z in zs], "adaptive_bottleneck", alpha, m0, cap, 10 ** 9, g_floor)
        dec = [g for (kind, g, _) in log if kind == "alloc"]
        assert dec == ref["decisions"] and fast["n"] == ref["n"] and fast["crossed"] == ref["crossed"]
        # no peeking: overwriting every not-yet-consumed value cannot change any decision
        poisoned = []
        for g, z in enumerate(zs):
            zz = z.copy()
            zz[fast["n"][g]:] = rng.choice([-1.0, 50.0], len(zz) - fast["n"][g])
            poisoned.append(prefix_states(zz))
        log2 = []
        allocate(poisoned, "adaptive_bottleneck", alpha, m0, cap, 10 ** 9, g_floor, log=log2)
        assert log2 == log
        # pilot first: the first K log entries are the m0 pilots of every group
        assert [e[0] for e in log[:K]] == ["pilot"] * K
        n_dec += len(dec)
        checked += 1
    assert checked >= 1
