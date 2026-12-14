"""Finite-bin density-ratio confidence set for ECG CSRA V5.1 (copied verbatim from spec/ratio_set_reference.py, plus additions at the end)."""
from dataclasses import dataclass
import numpy as np
from scipy.stats import beta

class UncertifiableSupport(RuntimeError):
    """Raised when a finite W_max cannot be established."""

@dataclass(frozen=True)
class HistRatioSet:
    w_lo: np.ndarray
    w_hi: np.ndarray
    p_lo: np.ndarray
    p_hi: np.ndarray
    q_lo: np.ndarray
    q_hi: np.ndarray
    delta: float

    @property
    def w_max(self) -> float:
        return float(np.max(self.w_hi))

def cp_interval(k: int, n: int, tail: float) -> tuple[float, float]:
    if n <= 0 or not (0.0 < tail < 0.5) or not (0 <= k <= n):
        raise ValueError("invalid Clopper-Pearson arguments")
    lo = 0.0 if k == 0 else float(beta.ppf(tail, k, n-k+1))
    hi = 1.0 if k == n else float(beta.ppf(1.0-tail, k+1, n-k))
    return lo, hi

def build_hist_ratio_set(src_counts, tgt_counts, delta: float = 0.025) -> HistRatioSet:
    src = np.asarray(src_counts, dtype=int)
    tgt = np.asarray(tgt_counts, dtype=int)
    if src.ndim != 1 or tgt.shape != src.shape or len(src) < 2:
        raise ValueError("counts must be same-length 1-D arrays with at least two bins")
    if np.any(src < 0) or np.any(tgt < 0) or src.sum() <= 0 or tgt.sum() <= 0:
        raise ValueError("invalid counts")
    if not (0.0 < delta < 1.0):
        raise ValueError("delta must lie in (0,1)")
    J = len(src)
    # 2J two-sided intervals; each interval has total error delta/(2J).
    # Each tail therefore receives delta/(4J).
    tail = delta / (4.0 * J)
    p_lo, p_hi, q_lo, q_hi = [], [], [], []
    for j in range(J):
        pl, pu = cp_interval(int(src[j]), int(src.sum()), tail)
        ql, qu = cp_interval(int(tgt[j]), int(tgt.sum()), tail)
        p_lo.append(pl); p_hi.append(pu)
        q_lo.append(ql); q_hi.append(qu)
    p_lo = np.asarray(p_lo, dtype=float); p_hi = np.asarray(p_hi, dtype=float)
    q_lo = np.asarray(q_lo, dtype=float); q_hi = np.asarray(q_hi, dtype=float)
    if np.any(p_lo <= 0.0):
        raise UncertifiableSupport("source-bin lower confidence bound is zero; finite W_max cannot be certified")
    w_lo = q_lo / p_hi
    w_hi = q_hi / p_lo
    if not np.all(np.isfinite(w_hi)):
        raise UncertifiableSupport("non-finite density-ratio upper bound")
    if np.any(w_lo < 0) or np.any(w_hi < w_lo):
        raise RuntimeError("invalid ratio confidence interval")
    return HistRatioSet(w_lo, w_hi, p_lo, p_hi, q_lo, q_hi, float(delta))

def robust_lower_gain(D, bin_id, ratio_set: HistRatioSet):
    D = np.asarray(D, dtype=float)
    b = np.asarray(bin_id, dtype=int)
    if D.shape != b.shape:
        raise ValueError("D and bin_id shapes differ")
    if np.any(b < 0) or np.any(b >= len(ratio_set.w_lo)):
        raise ValueError("bin_id outside registered partition")
    lo, hi = ratio_set.w_lo[b], ratio_set.w_hi[b]
    return np.where(D >= 0.0, lo * D, hi * D)

def robust_z(D_lower, gamma: float, loss_gain_bound: float, w_max: float):
    denom = w_max * loss_gain_bound + gamma
    if denom <= 0 or not np.isfinite(denom):
        raise ValueError("invalid robust e-process normalization")
    z = (np.asarray(D_lower, dtype=float) - gamma) / denom
    if not np.all(np.isfinite(z)):
        raise ValueError("non-finite robust Z")
    if np.min(z) < -1.0 - 1e-10:
        raise ValueError("proved Z >= -1 lower bound was violated")
    return np.maximum(z, -1.0)  # floating-point roundoff only


# ---------------------------------------------------------------- V5.1 additions (S0-07, robust certificate)
def check_error_budget(alpha: float, delta: float, target: float = 0.05) -> None:
    """Total false-certificate budget is alpha + delta_ratio; reject configs that exceed the registered target."""
    if not (0 < alpha < 1 and 0 < delta < 1):
        raise ValueError("alpha and delta must lie in (0,1)")
    if alpha + delta > target + 1e-12:
        raise ValueError(f"alpha+delta={alpha + delta} exceeds registered error budget {target}")


def robust_certify(D, bin_id, src_counts, tgt_counts, alpha=0.025, delta=0.025, gamma=0.0, B_S=1.0, target=0.05):
    """Full S pipeline for one replicate. Returns dict with status in
    {CERTIFIED, NOT_CERTIFIED, ABSTAIN_UNBOUNDED_RATIO}; never clips weights or substitutes epsilon."""
    from ecl.evalue import MixtureBettingEProcess, log_threshold
    check_error_budget(alpha, delta, target)
    try:
        rs = build_hist_ratio_set(src_counts, tgt_counts, delta)
    except UncertifiableSupport as e:
        return dict(status="ABSTAIN_UNBOUNDED_RATIO", certified=False, reason=str(e), w_max=None, ratio_set=None)
    Dl = robust_lower_gain(D, bin_id, rs)
    z = robust_z(Dl, gamma, B_S, rs.w_max)
    ok, n_used, lw = MixtureBettingEProcess().run(z, log_threshold(alpha))
    return dict(status="CERTIFIED" if ok else "NOT_CERTIFIED", certified=bool(ok), n_used=int(n_used),
                log_e=float(lw), w_max=rs.w_max, ratio_set=rs)
