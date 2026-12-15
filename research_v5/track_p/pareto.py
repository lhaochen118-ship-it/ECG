"""Track P — Pareto-safe groupwise certification (IUT) with predictable label allocation (V5.1 §5).

Global stream: iid population sample, used only by the global e-process (margin gamma_0).
Group streams: iid conditional on group g, used only by group g's e-process (margin -epsilon_g, needs B_P > epsilon_g).
Accept iff global AND every group e-process cross 1/alpha (intersection-union; no Bonferroni across groups).

Efficient exact simulation: each stream is consumed strictly in order, so the e-process state of group g after
n_g of its labels is a function of its first n_g values only. We precompute those prefix states; an allocator reads
only the state at the current n_g (never a later index), which is exactly the information a sequential
implementation has (P0-05 checks this against a step-by-step MixtureBettingEProcess implementation).
"""
from __future__ import annotations

import numpy as np
from scipy.special import logsumexp

from ecl.evalue import DEFAULT_GRID, MixtureBettingEProcess, log_threshold
from research_v5.common.core import normalize_gain


def z_global(D, gamma0, B):
    return normalize_gain(D, gamma0, B)


def z_group(D, eps, B):
    if not B > eps:
        raise ValueError("B_P must exceed epsilon_g")
    return normalize_gain(D, -eps, B)


def iut_accept(global_crossed, group_crossed):
    return bool(global_crossed) and all(bool(g) for g in group_crossed)


def prefix_states(z, grid=DEFAULT_GRID):
    """For one stream z (len n): logE[k], ghat[k] after k = 0..n observations (index k = #observations used)."""
    z = np.maximum(np.asarray(z, float), -1.0)
    n = len(z)
    acc = np.zeros((n + 1, len(grid)))
    if n:
        acc[1:] = np.cumsum(np.log1p(z[:, None] * grid[None, :]), axis=0)
    logE = logsumexp(acc, axis=1) - np.log(len(grid))
    k = np.arange(n + 1, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        ghat = np.where(k > 0, acc.max(axis=1) / np.maximum(k, 1), 0.0)
    return logE, ghat


def first_cross(logE, thr):
    """Smallest k >= 1 with logE[k] >= thr (number of labels used), or None."""
    hit = np.flatnonzero(logE[1:] >= thr)
    return int(hit[0]) + 1 if hit.size else None


class BottleneckAllocator:
    """Adaptive bottleneck rule (spec §5.3, no-futility variant): among active groups, request the next label from
    the group with the largest need_g = max(0, log(1/alpha) - logE_g) / max(ghat_g, g_floor). Ties (relative 1e-9) -> lowest index.
    `choose` receives only the past state (logE_g, ghat_g at the current n_g) — nothing about future labels."""

    def __init__(self, alpha, g_floor):
        self.thr, self.g_floor = log_threshold(alpha), g_floor

    def choose(self, active, logE_now, ghat_now):
        needs = [max(0.0, self.thr - logE_now[g]) / max(ghat_now[g], self.g_floor) for g in active]
        top = max(needs)
        # needs equal up to floating-point summation order (relative 1e-9) are ties -> lowest group index
        for g, nd in zip(active, needs):
            if nd >= top - 1e-9 * max(1.0, abs(top)):
                return g


def allocate(states, policy, alpha, m0, cap, budget, g_floor, log=None):
    """Run one allocation given per-group prefix states [(logE, ghat), ...] (each of length cap+1).
    Returns dict(n=labels per group, crossed per group, stop_reason). `log` (list) receives every decision."""
    K = len(states)
    thr = log_threshold(alpha)
    n = [0] * K
    crossed = [False] * K
    used = 0
    # 1) pilot: every group gets exactly m0 labels first (P1-09)
    for g in range(K):
        take = min(m0, cap)
        n[g] = take
        used += take
        crossed[g] = first_cross(states[g][0][: take + 1], thr) is not None
        if log is not None:
            log.append(("pilot", g, take))
    alloc = BottleneckAllocator(alpha, g_floor)
    rr = 0
    stop = None
    while True:
        active = [g for g in range(K) if not crossed[g]]
        if not active:
            stop = "all_crossed"
            break
        if used >= budget:
            stop = "budget"
            break
        if policy == "adaptive_bottleneck":
            g = alloc.choose(active, [states[h][0][n[h]] for h in range(K)], [states[h][1][n[h]] for h in range(K)])
        elif policy == "uniform":            # equal allocation over ALL groups (round robin), crossed or not
            g = rr % K
            rr += 1
        elif policy == "active_round_robin":  # secondary diagnostic: round robin over not-yet-crossed groups
            g = active[rr % len(active)]
            rr += 1
        else:
            raise ValueError(policy)
        if n[g] >= cap:                       # only reachable for an already-crossed group under uniform
            continue
        if log is not None:
            log.append(("alloc", g, n[g]))
        n[g] += 1
        used += 1
        if not crossed[g] and states[g][0][n[g]] >= thr:
            crossed[g] = True
        if not crossed[g] and n[g] >= cap:   # an uncrossed group exhausted its cap: it can no longer certify
            stop = "cap"
            break
    return dict(n=n, crossed=crossed, stop_reason=stop, used=used)


def sequential_reference(streams, policy, alpha, m0, cap, budget, g_floor):
    """Step-by-step implementation with fresh MixtureBettingEProcess objects (used by P0-05 to verify `allocate`)."""
    K = len(streams)
    thr = log_threshold(alpha)
    procs = [MixtureBettingEProcess() for _ in range(K)]
    logs = [np.zeros(len(DEFAULT_GRID)) for _ in range(K)]
    n = [0] * K
    crossed = [False] * K
    used = 0
    decisions = []

    def take(g):
        nonlocal used
        z = streams[g][n[g]]
        procs[g].update(z)
        logs[g] = logs[g] + np.log1p(DEFAULT_GRID * max(z, -1.0))
        n[g] += 1
        used += 1
        if procs[g].log_wealth >= thr:
            crossed[g] = True

    for g in range(K):
        for _ in range(min(m0, cap)):
            if not crossed[g]:
                take(g)
            else:
                n[g] += 1
                used += 1
    alloc = BottleneckAllocator(alpha, g_floor)
    rr = 0
    while True:
        active = [g for g in range(K) if not crossed[g]]
        if not active or used >= budget:
            break
        if policy == "adaptive_bottleneck":
            gh = [float(np.max(logs[h]) / n[h]) if n[h] else 0.0 for h in range(K)]
            g = alloc.choose(active, [procs[h].log_wealth for h in range(K)], gh)
        else:
            raise ValueError("reference implemented for adaptive policy only")
        decisions.append(g)
        take(g)
        if not crossed[g] and n[g] >= cap:
            break
    return dict(n=n, crossed=crossed, decisions=decisions)
