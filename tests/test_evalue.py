"""Unit tests for the certification engine (Job J1.1 in the plan).

Run: python -m pytest -q tests/test_evalue.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ecl.evalue import DEFAULT_GRID, MixtureBettingEProcess, log_threshold  # noqa: E402


def anytime_rejection_rate(sampler, alpha=0.05, n_steps=1000, reps=2000, seed=0):
    """Vectorised version of MixtureBettingEProcess.run over many replications."""
    rng = np.random.default_rng(seed)
    z = sampler(rng, (reps, n_steps))
    logw = np.cumsum(np.log1p(z[:, :, None] * DEFAULT_GRID[None, None, :]), axis=1)
    m = logw.max(axis=2, keepdims=True)
    log_mix = (m + np.log(np.mean(np.exp(logw - m), axis=2, keepdims=True)))[..., 0]
    crossed = log_mix >= log_threshold(alpha)
    first = np.where(crossed.any(axis=1), crossed.argmax(axis=1) + 1, -1)
    return float(np.mean(first > 0)), first


NULL_SAMPLERS = {
    "rademacher": lambda r, s: r.choice([-1.0, 1.0], size=s),
    "skewed": lambda r, s: np.where(r.random(s) < 0.1, -1.0, 1.0 / 9.0),
    "small_var": lambda r, s: np.clip(r.normal(0.0, 0.05, size=s), -1, None),
    "heavy_upper": lambda r, s: np.where(r.random(s) < 0.5, -0.5, r.exponential(0.5, size=s)),
}


def test_type_one_error_under_worst_case_null():
    for name, sampler in NULL_SAMPLERS.items():
        rate, _ = anytime_rejection_rate(sampler)
        # Ville: rate <= alpha. Allow Monte-Carlo slack of 3 standard errors.
        assert rate <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 2000), (name, rate)


def test_power_under_alternative():
    rate, first = anytime_rejection_rate(lambda r, s: np.clip(r.normal(0.05, 0.3, size=s), -1, None))
    assert rate > 0.9
    assert np.median(first[first > 0]) < 600


def test_class_matches_vectorised():
    rng = np.random.default_rng(3)
    z = np.clip(rng.normal(0.1, 0.3, size=500), -1, None)
    ok, n, lw = MixtureBettingEProcess().run(z, log_threshold(0.05))
    _, first = anytime_rejection_rate(lambda r, s: np.broadcast_to(z, s), reps=1, n_steps=500)
    assert ok and n == first[0]


if __name__ == "__main__":
    for name, sampler in NULL_SAMPLERS.items():
        print(name, anytime_rejection_rate(sampler)[0])
    r, f = anytime_rejection_rate(lambda r, s: np.clip(r.normal(0.05, 0.3, size=s), -1, None))
    print("power", r, "median stop", np.median(f[f > 0]))
