"""W2 — S1-01..S1-20 synthetic calibration / power / stress (registered design matrix below).

Every replicate draws: U_S^design counts (m_S = m, from p), S-row bin counts (n_S = n_V, from p) for the support gate,
U_T^mass counts (m, from q), V rows (n_V, from p) and evaluates the certificate against the EXACT analytic truth
(research_v6/saber/synth.py). Truth of a deployed policy a: Delta_T(a) = sum_j q_j mu_T,j(a_j).
False certificate: state == CERTIFIED_IMPROVEMENT and Delta_T(a*) <= gamma (= 0).
"""
from __future__ import annotations

import time

import numpy as np

from research_v5.common.eproc import first_crossing
from research_v5.track_s.ratio_set import UncertifiableSupport, build_hist_ratio_set, robust_lower_gain, robust_z
from research_v6.common.betting_cs import LAMBDAS, log_e_path_at, lower_cs_batch
from research_v6.common.core import make_rng
from research_v6.common.saber_reference import build_target_mass_set, robust_mass_min
from research_v6.saber.certificate import certify
from research_v6.saber.local_patch import huber
from research_v6.saber.partition import support_gate
from research_v6.saber.synth import Design

ALPHA, DELTA, BUDGET = 0.025, 0.025, 0.05
GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
REPS = {"smoke": 100, "screening": 500}
CH = 100


# ---------------------------------------------------------------- registered designs
def _alt(J):
    return dict(g=0.5, beta=0.45, sigma=1.0)


def _nullb(g=0.5, sigma=1.0):
    return dict(g=g, beta=0.125 * np.asarray(g, float), sigma=sigma)


def _tilt_beta(beta_eff, s, c):
    """Source beta such that the TARGET within-bin mean equals beta_eff under tilt c."""
    from research_v6.saber.synth import mean_u_tilt
    return beta_eff - s * (mean_u_tilt(c) - 0.5)


U4 = np.full(4, 0.25)
P_DEC, Q_INC = np.array([.4, .3, .2, .1]), np.array([.1, .2, .3, .4])


def designs():
    D = []

    def add(test, did, full, n=2000, m=2000, Lw=0.0, **kw):
        D.append(dict(test_id=test, design_id=did, full=full, n=n, m=m, Lw=Lw, kw=kw))

    for n in (500, 2000, 5000):
        add("S1-01", f"null0_n{n}", 5000, n=n, p=U4, q=U4, g=.5, beta=0.0, sigma=1.0)
        add("S1-01", f"nullB_n{n}", 5000, n=n, p=U4, q=U4, **_nullb())
        g = np.array([.3, .5, .8, 1.2])
        add("S1-02", f"hetnull_n{n}", 5000, n=n, p=P_DEC, q=Q_INC, g=g, beta=.125 * g,
            sigma=np.array([.5, 1, 1.5, 2]))
    P17, Q17 = np.array([.85, .05, .05, .05]), np.array([.05, .05, .05, .85])
    for n in (500, 2000, 5000):
        add("S1-03", f"ratio17_alt_n{n}", 2000, n=n, p=P17, q=Q17, **_alt(4))
    add("S1-03", "ratio17_nullB_n2000", 2000, p=P17, q=Q17, **_nullb())
    for Lw in (.25, .5, 1.0):
        s = -2.0
        bnull = _tilt_beta(.125 * .5, s, Lw)
        add("S1-04", f"tiltnull_Lw{Lw}", 2000, Lw=Lw, p=U4, q=Q_INC, g=.5, beta=bnull, sigma=1.0, s=s, c=Lw)
        add("S1-04", f"tiltalt_Lw{Lw}", 2000, Lw=Lw, p=U4, q=Q_INC, g=.5, beta=_tilt_beta(.45, s, Lw), sigma=1.0,
            s=s, c=Lw)
    for c in (2.0, 4.0):
        add("S1-05", f"beyond_c{c}_Lw0.5", 1000, Lw=0.5, p=U4, q=Q_INC, g=.5, beta=_tilt_beta(.125 * .5, -2.0, .5),
            sigma=1.0, s=-2.0, c=c)
    for d in (.3, .8):
        add("S1-06", f"concept_drift{d}", 1000, p=U4, q=np.array([.1, .1, .1, .7]), g=.5, beta=.45, sigma=1.0,
            drift=np.array([0, 0, 0, d]))
    for n in (500, 2000):
        add("S1-07", f"hole_n{n}", 2000, n=n, p=np.array([1 / 3, 1 / 3, 1 / 3, 0]), q=np.array([.2, .2, .2, .4]),
            g=.5, beta=np.array([.45, .45, .45, -.5]), sigma=1.0)
    for m in (500, 2000, 10000):
        add("S1-08", f"rare_m{m}", 2000, m=m, p=U4, q=np.array([.33, .33, .335, .005]), g=.5,
            beta=np.array([.45, .45, .45, .0625]), sigma=1.0)
    for n in (500, 2000, 5000):
        add("S1-09", f"onebin_n{n}", 2000, n=n, p=np.array([.3, .3, .3, .1]), q=np.array([.15, .15, .15, .55]),
            g=.5, beta=np.array([.0625, .0625, .0625, .6]), sigma=1.0)
        add("S1-10", f"mixed_n{n}", 2000, n=n, p=U4, q=U4, g=.5, beta=np.array([.45, .45, -.3, -.3]), sigma=1.0)
        add("S1-11", f"lowvar_n{n}", 2000, n=n, p=np.full(2, .5), q=np.full(2, .5), g=.2, beta=.12, sigma=.2)
    for n in (2000, 5000):
        add("S1-12", f"hivar_alt_n{n}", 2000, n=n, p=U4, q=U4, g=.5, beta=.45, sigma=3.0)
        add("S1-12", f"hivar_nullB_n{n}", 2000, n=n, p=U4, q=U4, **_nullb(sigma=3.0))
    add("S1-13", "interior_opt", 2000, p=U4, q=U4, g=.6, beta=.6 * np.array([.25, .5, .75, 1.0]), sigma=.5)
    for n in (500, 1000, 2000, 5000):
        add("S1-14", f"hinoiseA_n{n}", 5000, n=n, p=P_DEC, q=Q_INC, g=.5, beta=.6, sigma=2.0)
        add("S1-14", f"hinoiseB_n{n}", 5000, n=n, p=P_DEC, q=Q_INC, g=.5, beta=.3, sigma=2.0)
    q8 = np.array([.02, .04, .06, .08, .12, .16, .22, .30])
    b8 = np.array([.45, -.3] * 4)
    for m in (200, 500, 2000):
        add("S1-15", f"mass_m{m}", 2000, m=m, p=np.full(8, 1 / 8), q=q8, g=.5, beta=b8, sigma=1.0)
    add("S1-16", "adapt_hinoiseA", 2000, n=5000, p=P_DEC, q=Q_INC, g=.5, beta=.6, sigma=2.0)
    add("S1-16", "adapt_onebin", 2000, n=5000, p=np.array([.3, .3, .3, .1]), q=np.array([.15, .15, .15, .55]),
        g=.5, beta=np.array([.0625, .0625, .0625, .6]), sigma=1.0)
    add("S1-16", "adapt_nullB", 2000, n=5000, p=P_DEC, q=Q_INC, **_nullb())
    add("S1-17", "anytime_nullB", 5000, n=5000, p=U4, q=U4, **_nullb())
    g = np.array([.3, .5, .8, 1.2])
    add("S1-17", "anytime_hetnull", 5000, n=5000, p=P_DEC, q=Q_INC, g=g, beta=.125 * g,
        sigma=np.array([.5, 1, 1.5, 2]))
    for J in (2, 4, 8, 16):
        add("S1-18", f"J{J}_alt", 2000, p=np.full(J, 1 / J), q=np.full(J, 1 / J), g=.5, beta=.45, sigma=1.0)
    add("S1-19", "G_zero", 2000, p=U4, q=U4, g=0.0, beta=.45, sigma=1.0)
    add("S1-19", "G_tiny_useless", 2000, p=U4, q=U4, g=1e-3, beta=0.0, sigma=1.0)
    add("S1-20", "J8_nullB", 2000, p=np.full(8, 1 / 8), q=np.full(8, 1 / 8), **_nullb())
    return D


DES = {(d["test_id"], d["design_id"]): d for d in designs()}


def units(level):
    out = []
    k = 0
    for d in designs():
        R = d["full"] if level == "full" else REPS[level]
        for a in range(0, R, CH):
            cost = d["n"] / 2000 * (4 if d["test_id"] == "S1-16" else 1)
            out.append(dict(test_id=d["test_id"], design_id=d["design_id"], unit_id=f"{d['design_id']}|{a}",
                            start=a, count=min(CH, R - a), level=level, cost=cost))
            k += 1
    return out


# ---------------------------------------------------------------- baselines (global patch a=1 unless stated)
def _global_D(des, b, y, a=1.0):
    G = des.g[b]
    return huber(y, 0.0, des.huber_delta) - huber(y, a * np.clip(G, -des.caps[b], des.caps[b]), des.huber_delta)


def s_pointwise(des, b, y, src, tgt):
    """V5 S track (ratio-envelope, alpha .025 + delta .025), global patch a=1."""
    B = des.huber_delta * float(np.max(des.caps))
    if B <= 0:
        return dict(cert=False, n_used=None, status="NO_PATCH")
    try:
        rs = build_hist_ratio_set(src, tgt, DELTA)
    except UncertifiableSupport:
        return dict(cert=False, n_used=None, status="ABSTAIN_UNBOUNDED_RATIO")
    z = robust_z(robust_lower_gain(_global_D(des, b, y), b, rs), 0.0, B, rs.w_max)
    c, n_used, _ = first_crossing(z[None, :], ALPHA)
    return dict(cert=bool(c[0]), n_used=int(n_used[0]) if c[0] else None, status="ok", w_max=rs.w_max)


def wltt(des, b, y, src, tgt, scales=(1.0,)):
    """Weighted LTT (Almeida et al. 2025): plug-in histogram weights, betting test of E_S[w D] > 0 at level .05
    (Bonferroni over the scale grid). Weight-estimation error is NOT accounted for (as in the paper)."""
    B = des.huber_delta * float(np.max(des.caps))
    if B <= 0:
        return dict(cert=False, a=0.0, status="NO_PATCH")
    if np.any((src == 0) & (tgt > 0)):
        return dict(cert=False, a=0.0, status="ABSTAIN_UNBOUNDED_RATIO")
    w = np.where(src > 0, (tgt / tgt.sum()) / np.maximum(src / src.sum(), 1e-300), 0.0)
    wm = float(w.max())
    best, best_a = None, 0.0
    for a in scales:
        z = w[b] * _global_D(des, b, y, a) / (wm * B * a)
        c, n_used, _ = first_crossing(np.maximum(z, -1.0)[None, :], BUDGET / len(scales))
        if c[0]:
            mu = float(np.mean(w[b] * _global_D(des, b, y, a)))
            if best is None or mu > best:
                best, best_a = mu, a
    return dict(cert=best is not None, a=best_a, status="ok")


def v5_global(des, b, y):
    """V5 E-track style global certificate on the source stream (ignores shift), a=1, level .05."""
    B = des.huber_delta * float(np.max(des.caps))
    if B <= 0:
        return False
    return bool(first_crossing((_global_D(des, b, y) / B)[None, :], BUDGET)[0][0])


def eb_fixed(des, b, y):
    """Maurer–Pontil empirical-Bernstein fixed-n lower bound, level .05, range 2B."""
    B = des.huber_delta * float(np.max(des.caps))
    D = _global_D(des, b, y)
    n = len(D)
    if B <= 0 or n < 2:
        return False
    lb = D.mean() - np.sqrt(2 * D.var(ddof=1) * np.log(2 / BUDGET) / n) - 7 * 2 * B * np.log(2 / BUDGET) / (3 * (n - 1))
    return bool(lb > 0)


# ---------------------------------------------------------------- sequential certification time (exact)
def cert_time(des, active, b, y, mass_counts, Lw, alpha_each, n_max, scales=GRID, return_status=False):
    """First n <= n_max at which SABER would certify (LCB > 0), checking every n, using the identity
    l_j > 0  <=>  exists a: E_{j,a,n_j}(kappa_{j,a}) >= 1/alpha_each  (monotone e-value in theta), and
    LCB > 0  <=>  sum_{j: l_j = 0} q_j^U < 1   (all l_j >= 0). Returns None if never."""
    Q = build_target_mass_set(mass_counts, DELTA)
    J = des.J
    thr = np.log(1 / alpha_each)
    first_pos = np.full(J, np.inf)            # global time index at which bin j first gets l_j > 0
    pos_any = np.zeros((J, n_max), bool)
    for j in range(J):
        if not active[j]:
            continue
        idx = np.flatnonzero(b[:n_max] == j)
        if len(idx) == 0:
            continue
        ok = np.zeros(len(idx), bool)
        for a in scales:
            if a == 0:
                continue
            B = des.huber_delta * a * des.caps[j]
            if B <= 0:
                continue
            k = 0.5 * B * np.expm1(Lw * 1.0)
            if k >= B:
                continue
            D = huber(y[idx], 0.0, des.huber_delta) - huber(y[idx], a * np.clip(des.g[j], -des.caps[j],
                                                                                   des.caps[j]), des.huber_delta)
            ok |= log_e_path_at(np.clip(D, -B, B), B, k) >= thr
        pos_any[j, idx] = ok
        # l_j>0 status holds from idx[i] until the next row of bin j
        st = np.zeros(n_max, bool)
        if len(idx):
            fill = np.full(n_max, -1)
            fill[idx] = np.arange(len(idx))
            last = np.maximum.accumulate(fill)
            st = np.where(last >= 0, ok[np.maximum(last, 0)], False)
        pos_any[j] = st
    zero_mass = np.sum(Q.q_high[:, None] * (~pos_any), axis=0)
    cert = zero_mass < 1 - 1e-12
    if return_status:
        return cert
    if not cert.any():
        return None
    return int(np.argmax(cert)) + 1


# ---------------------------------------------------------------- one replicate
def rep(d, rng, test):
    kw = d["kw"]
    des = Design(**kw)
    J, n, m = des.J, d["n"], d["m"]
    src = rng.multinomial(m, des.p)                      # U_S^design
    nS = rng.multinomial(n, des.p)                       # S rows per bin (gate)
    tgt = rng.multinomial(m, des.q)                      # U_T^mass
    A, pl, _, _ = support_gate(np.repeat(np.arange(J), src), np.repeat(np.arange(J), nS), J)
    b, y = des.source_rows(rng, n)
    t0 = time.time()
    c = certify(y, np.zeros(n), des.g[b], b, A, des.caps, des.huber_delta, tgt, d["Lw"], np.ones(J))
    rt = time.time() - t0
    a = np.asarray(c["a"], float) if c.get("state") != "ABSTAIN" else np.zeros(J)
    dep = a if c.get("deploy") else np.zeros(J)
    truth_sel = des.target_gain(a)
    truth_dep = des.target_gain(dep)
    out = dict(state=c["state"], cert=bool(c.get("deploy", False)), truth_dep=truth_dep, truth_sel=truth_sel,
               LCB=c.get("LCB"), rt=rt, n_active=int(A.sum()))
    out["false_cert"] = bool(out["cert"] and truth_sel <= 0)
    if c["state"] != "ABSTAIN":
        sc = np.asarray(GRID)
        muS = np.array([des.mu_S(np.full(J, s)) for s in sc]).T
        muT = np.array([des.mu_T(np.full(J, s)) for s in sc]).T
        act = A[:, None] & (sc[None, :] > 0)
        out["cs_cover"] = bool(np.all(c["L"][act] <= muS[act] + 1e-12))
        out["tr_cover"] = bool(np.all((c["L"] - c["kappa"])[act] <= muT[act] + 1e-12))
        out["q_cover"] = bool(np.all(des.q >= c["q_low"] - 1e-15) and np.all(des.q <= c["q_high"] + 1e-15))
        out["lcb_viol"] = bool(c["LCB"] > truth_sel + 1e-12)
        ks = [int(np.flatnonzero(sc == a[j])[0]) for j in range(J)]
        out["sel_cover"] = bool(all(c["L"][j, ks[j]] <= muS[j, ks[j]] + 1e-12 for j in range(J) if a[j] > 0))
        out["a"] = a.tolist()
        out["harmful_sel"] = bool(np.any((a > 0) & (des.mu_T(a) < 0)))
        out["oracle_cert"] = bool(np.dot(des.q, np.asarray(c["l"])) > 0)
    out["a_inactive_nonzero"] = bool(np.any(a[~A] != 0))
    if test in ("S1-03", "S1-07", "S1-09", "S1-14", "S1-12", "S1-10", "S1-06", "S1-04", "S1-05"):
        sp = s_pointwise(des, b, y, src, tgt)
        out["sp_cert"] = sp["cert"]
        out["sp_status"] = sp["status"]
        out["sp_false"] = bool(sp["cert"] and des.target_gain(np.ones(J)) <= 0)
        wl = wltt(des, b, y, src, tgt)
        out["wltt_cert"], out["wltt_status"] = wl["cert"], wl["status"]
        out["wltt_false"] = bool(wl["cert"] and des.target_gain(np.ones(J)) <= 0)
        wg = wltt(des, b, y, src, tgt, scales=(.25, .5, .75, 1.0))
        out["wlttgrid_cert"] = wg["cert"]
        out["wlttgrid_false"] = bool(wg["cert"] and des.target_gain(np.full(J, wg["a"])) <= 0)
        cf = certify(y, np.zeros(n), des.g[b], b, A, des.caps, des.huber_delta, tgt, d["Lw"], np.ones(J),
                     scales=(0.0, 1.0))
        out["fixed_cert"] = bool(cf.get("deploy", False))
        out["fixed_false"] = bool(out["fixed_cert"] and des.target_gain(np.asarray(cf["a"])) <= 0)
        out["global_naive_gain"] = des.target_gain(np.where(A | True, 1.0, 0.0))
    if test == "S1-11":
        out["v5_cert"] = v5_global(des, b, y)
        out["eb_cert"] = eb_fixed(des, b, y)
    if test == "S1-14":
        al = ALPHA / max(int(A.sum()) * 4, 1)
        out["ltc_saber"] = cert_time(des, A, b, y, tgt, d["Lw"], al, n)
        sp = s_pointwise(des, b, y, src, tgt)
        out["ltc_sp"] = sp.get("n_used")
    if test == "S1-20":
        # naive lesion: every (bin, scale) at unadjusted alpha (invalid by design)
        sc = np.asarray(GRID)
        streams, Bs, keys = [], [], []
        for j in range(J):
            for k, s in enumerate(sc):
                if s == 0:
                    continue
                B = des.huber_delta * s * des.caps[j]
                m_ = b == j
                D = huber(y[m_], 0.0, des.huber_delta) - huber(y[m_], s * des.g[j], des.huber_delta)
                streams.append(D); Bs.append(B); keys.append((j, k))
        Ln = lower_cs_batch(streams, Bs, ALPHA)
        muS = np.array([des.mu_S(np.full(J, s)) for s in sc]).T
        out["naive_any_miss"] = bool(any(Ln[i] > muS[j, k] + 1e-12 for i, (j, k) in enumerate(keys)))
        l = np.zeros(J)
        for i, (j, k) in enumerate(keys):
            l[j] = max(l[j], Ln[i])
        Qs = build_target_mass_set(tgt, DELTA)
        lcb_n, _ = robust_mass_min(l, Qs.q_low, Qs.q_high)
        out["naive_false_cert"] = bool(lcb_n > 0)          # every positive scale is a null here
    return out


def rep_adaptive(d, rng, mode):
    """S1-16: sequential label acquisition with fresh bin-conditional source draws (T7), budget n=5000,
    batch 100 labels, pilot 100 per active bin (rr/adaptive). Certification is checked at every batch end.
    uniform / rr: the label sequence does not depend on the data, so the certified status at each batch end is read
    from the exact status vector (cert_time identity, cross-checked against certify() in development).
    adaptive: priority q*_j B_j / sqrt(n_j + 1) with q* = current robust-LP minimiser -> full inversion per batch."""
    des = Design(**d["kw"])
    J, nmax, m = des.J, d["n"], d["m"]
    src = rng.multinomial(m, des.p)
    nS = rng.multinomial(nmax, des.p)
    tgt = rng.multinomial(m, des.q)
    A, _, _, _ = support_gate(np.repeat(np.arange(J), src), np.repeat(np.arange(J), nS), J)
    act = np.flatnonzero(A)
    al = ALPHA / max(len(act) * 4, 1)
    if mode in ("uniform", "rr"):
        if mode == "uniform":
            b, y = des.source_rows(rng, nmax)
        else:
            seq = list(np.repeat(act, 100)) if len(act) else []
            k = 0
            while len(seq) < nmax and len(act):
                seq += [act[k % len(act)]] * 100
                k += 1
            seq = np.asarray(seq[:nmax], int) if len(act) else np.zeros(nmax, int)
            b, y = des.rows_in_bins(rng, seq)
        st = cert_time(des, A, b, y, tgt, d["Lw"], al, nmax, return_status=True)
        start = 100 if mode == "uniform" else 100 * max(len(act), 1)
        for nb in range(start, nmax + 1, 100):
            if st[nb - 1]:
                c = certify(y[:nb], np.zeros(nb), des.g[b[:nb]], b[:nb], A, des.caps, des.huber_delta, tgt,
                            d["Lw"], np.ones(J))
                return dict(ltc=nb, cert=True, false_cert=bool(des.target_gain(c["a"]) <= 0))
        return dict(ltc=None, cert=False, false_cert=False)
    bins, ys = [], []

    def draw(j, k):
        bb = np.full(k, j)
        _, yy = des.rows_in_bins(rng, bb)
        bins.append(bb); ys.append(yy)

    for j in act:
        draw(j, 100)
    used = sum(len(x) for x in bins)
    while True:
        b = np.concatenate(bins); y = np.concatenate(ys)
        c = certify(y, np.zeros(len(y)), des.g[b], b, A, des.caps, des.huber_delta, tgt, d["Lw"], np.ones(J))
        if c.get("deploy"):
            return dict(ltc=used, cert=True, false_cert=bool(des.target_gain(c["a"]) <= 0))
        if used >= nmax or c["state"] == "ABSTAIN" or not len(act):
            return dict(ltc=None, cert=False, false_cert=False)
        k = min(100, nmax - used)
        nj = np.bincount(b, minlength=J)
        Bj = des.huber_delta * des.caps
        pr = np.where(A, np.asarray(c["q_star"]) * Bj / np.sqrt(nj + 1), -np.inf)
        draw(int(np.argmax(pr)), k)
        used += k


def unit(u):
    d = DES[(u["test_id"], u["design_id"])]
    rows = []
    for r in range(u["start"], u["start"] + u["count"]):
        rng = make_rng(u["test_id"], r, f"{u['level']}|{u['design_id']}")
        if u["test_id"] == "S1-16":
            row = {}
            for mode in ("uniform", "rr", "adaptive"):
                o = rep_adaptive(d, make_rng(u["test_id"], r, f"{u['level']}|{u['design_id']}|{mode}"), mode)
                row.update({f"{mode}_{k}": v for k, v in o.items()})
        elif u["test_id"] == "S1-17":
            des = Design(**d["kw"])
            J = des.J
            src = rng.multinomial(d["m"], des.p)
            nS = rng.multinomial(d["n"], des.p)
            tgt = rng.multinomial(d["m"], des.q)
            A, _, _, _ = support_gate(np.repeat(np.arange(J), src), np.repeat(np.arange(J), nS), J)
            b, y = des.source_rows(rng, d["n"])
            t = cert_time(des, A, b, y, tgt, d["Lw"], ALPHA / max(int(A.sum()) * 4, 1), d["n"])
            row = dict(ever_cert=t is not None, t_cert=t)
        else:
            row = rep(d, rng, u["test_id"])
        row.update(rep_id=r)
        rows.append(row)
    return dict(u, n=d["n"], m=d["m"], Lw=d["Lw"], reps=rows)
