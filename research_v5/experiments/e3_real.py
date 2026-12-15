"""E3-01 — eight-task real development screen for FrozenBaseCRB (V5.1 §4.4). Development tasks only.

Per unit (task, n_update, seed): H/S/V/T split (H 50 / S 20 / V 15 / T 15; time order kept for temporal tasks,
whole groups for grouped tasks); n_update labels drawn from the S and V pools in ratio 20:15; arms:
  F_frozen (LightGBM on H) | CRB_uncert | CRB_cert | LGB_retrain_HS | LGB_retrain_HSV | LGB_tuned_HS.
ScoreStop / LTT / RP are not run: no valid implementation matching the estimand exists in the repository.
All arms are scored on the same sealed T with the Huber loss whose delta comes from y_S (the certified estimand).
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

from research_v5.common.core import MASTER_SEED, hash_array, hash_model, make_rng, peak_mb
from research_v5.common.splits import check_isolation, split_hsvt

TASKS = ["moneyball", "bike_sharing_dc", "diamonds", "wind_ireland", "house_prices_ames", "employee_salaries",
         "qsar_tid_11", "california_housing"]
CAL_PATH = Path("/home/user/rv1_data/v5/california_housing.parquet")
CAL_SHA = "6a7707eaff0d367045128aa474d623524893e6b394b598ec508aa7dfcf8423c0"
MAX_SHAPE = 20                  # SHAPE/PAIR candidates restricted to F's top-20 gain features (H-only information)
SIZES = {"smoke": (500,), "screening": (500, 2000, 5000), "full": (500, 2000, 5000, "full")}
SEEDS = {"smoke": 1, "screening": 5, "full": 5}
TUNE_GRID = [dict(num_leaves=nl, learning_rate=lr) for nl in (15, 31, 63) for lr in (0.03, 0.1)]


def load_task(slug):
    if slug == "california_housing":
        from research_v5.common.core import sha256_file
        if sha256_file(CAL_PATH) != CAL_SHA:
            raise RuntimeError("california_housing hash mismatch")
        df = pd.read_parquet(CAL_PATH)
        y = df["medianHouseValue"].to_numpy(float)
        X = df.drop(columns=["medianHouseValue"])
        return X, y, {}
    from research_v1.lib.tasks import load
    return load(slug)


def to_numeric(X):
    """Categoricals -> integer codes (NaN kept as NaN); everything float64. Same matrix for every arm."""
    out = np.empty((len(X), X.shape[1]))
    for j, c in enumerate(X.columns):
        v = X[c]
        if isinstance(v.dtype, pd.CategoricalDtype) or not pd.api.types.is_numeric_dtype(v):
            codes = pd.Categorical(v).codes.astype(float)
            codes[codes < 0] = np.nan
            out[:, j] = codes
        else:
            out[:, j] = v.to_numpy(float)
    return out


def _lgb(seed, **kw):
    import lightgbm as lgb
    p = dict(n_estimators=2000, learning_rate=0.05, num_leaves=31, min_child_samples=20, n_jobs=1,
             deterministic=True, force_row_wise=True, random_state=seed, verbose=-1)
    p.update(kw)
    return lgb.LGBMRegressor(**p)


def fit_es(X, y, rng, **kw):
    """LightGBM with early stopping on an inner 15% split of the given training rows only."""
    import lightgbm as lgb
    perm = rng.permutation(len(y))
    k = max(1, int(0.15 * len(y)))
    va, tr = perm[:k], perm[k:]
    m = _lgb(int(rng.integers(2 ** 31 - 1)), **kw)
    m.fit(X[tr], y[tr], eval_X=(X[va],), eval_y=(y[va],), callbacks=[lgb.early_stopping(100, verbose=False)])
    return m, float(m.best_score_["valid_0"]["l2"]) if m.best_score_ else np.inf


def crb_class():
    from ecl.candidates import base_library, pair_library
    from research_v5.track_e.frozen_base_crb import FrozenBaseCRB

    class RestrictedCRB(FrozenBaseCRB):
        """FrozenBaseCRB whose SHAPE candidates are limited to a fixed feature list chosen from F (H only)."""
        shape_features = None

        def _propose(self, XS, yS):
            d = XS.shape[1]
            lib = [sp for sp in base_library(d, self.kinds)
                   if sp.kind != "SHAPE" or self.shape_features is None or sp.features[0] in self.shape_features]
            stats = [s for s in (self._crossfit(sp, XS, yS) for sp in lib) if s is not None]
            if "PAIR" in self.kinds:
                shapes = sorted([s for s in stats if s["spec"].kind == "SHAPE"], key=lambda s: -s["snr"])
                top = [s["spec"].features[0] for s in shapes[: self.n_top_pair_features]]
                if len(top) >= 2:
                    stats += [s for s in (self._crossfit(sp, XS, yS) for sp in pair_library(top)) if s is not None]
            stats = [s for s in stats if s["mu"] > self.gamma]
            return sorted(stats, key=lambda s: -s["snr"])
    return RestrictedCRB


def unit(u):
    t0 = time.time()
    task, size, seed, level = u["task"], u["n_update"], u["seed"], u["level"]
    rng = make_rng(MASTER_SEED, "E", "E3-01", seed, f"{level}|{task}|{size}")
    X, y, meta = load_task(task)
    Xn = to_numeric(X)
    groups, tord = meta.get("groups"), meta.get("time")
    sp = split_hsvt(len(y), rng, groups=groups, time_order=tord)
    assert check_isolation(sp, len(y), groups)
    H, Sp, Vp, T = sp["H"], sp["S"], sp["V"], sp["T"]
    avail = len(Sp) + len(Vp)
    n = avail if size == "full" else int(size)
    base = dict(job_id="E3-REAL", test_id="E3-01", design_id=f"{task}|n={size}", replicate_id=seed, level=level,
                task=task, n_update_req=size, n_available=avail, regime=("temporal" if tord is not None else
                                                                        "grouped" if groups is not None else "iid"))
    if n > avail:
        return dict(base, status="ok", skipped="n_update exceeds available S+V pool")
    nS = int(round(n * 20 / 35))
    nV = n - nS
    if tord is not None:                       # most recent rows of each pool (closest to T); no shuffling
        S = Sp[np.argsort(tord[Sp])][-nS:]
        V = Vp[np.argsort(tord[Vp])][-nV:]
    else:
        S = rng.choice(Sp, nS, replace=False)
        V = rng.choice(Vp, nV, replace=False)
    XH, yH, XS, yS, XV, yV, XT, yT = Xn[H], y[H], Xn[S], y[S], Xn[V], y[V], Xn[T], y[T]
    out = dict(base, n_H=len(H), n_S=nS, n_V=nV, n_T=len(T), data_hash=hash_array(y),
               split_hash=hash_array(np.r_[H, -1, S, -1, V, -1, T]))
    ta = time.time()
    F, _ = fit_es(XH, yH, rng)
    t_F = time.time() - ta
    hF = hash_model(F)
    imp = F.booster_.feature_importance("gain")
    top = [int(j) for j in np.argsort(-imp)[:MAX_SHAPE]] if Xn.shape[1] > MAX_SHAPE else None
    Cls = crb_class()
    ta = time.time()
    m = Cls(alpha=0.05, gamma=0.0, random_state=int(rng.integers(2 ** 31 - 1)))
    m.shape_features = top
    m.fit_frozen(F, XS, yS, XV, yV)
    t_crb = time.time() - ta
    assert hash_model(F) == hF
    L = m.loss_ if hasattr(m, "loss_") else None
    ta = time.time()
    R_HS, _ = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng)
    t_hs = time.time() - ta
    ta = time.time()
    R_HSV, _ = fit_es(np.vstack([XH, XS, XV]), np.r_[yH, yS, yV], rng)
    t_hsv = time.time() - ta
    ta = time.time()
    best, best_s = None, np.inf
    for cfg in TUNE_GRID:                       # pre-registered 6-config budget on H u S
        mm, sc = fit_es(np.vstack([XH, XS]), np.r_[yH, yS], rng, **cfg)
        if sc < best_s:
            best, best_s, best_cfg = mm, sc, cfg
    t_tune = time.time() - ta
    # ---- sealed T opened only now
    preds = dict(F_frozen=F.predict(XT), CRB_cert=m.predict(XT), CRB_uncert=m.decision_function_uncert(XT)
                 if L is not None else F.predict(XT), LGB_retrain_HS=R_HS.predict(XT),
                 LGB_retrain_HSV=R_HSV.predict(XT), LGB_tuned_HS=best.predict(XT))
    if L is None:
        from ecl.losses import HuberLoss
        L = HuberLoss.from_targets(yS)
    lF = L.loss(yT, preds["F_frozen"])
    arms = {}
    for k, p in preds.items():
        la = L.loss(yT, p)
        arms[k] = dict(huber=float(la.mean()), huber_gain=float((lF - la).mean()),
                       huber_gain_rel=float((lF - la).mean() / lF.mean()),
                       rmse=float(np.sqrt(np.mean((yT - p) ** 2))), mae=float(np.mean(np.abs(yT - p))))
    out.update(arms=arms, crb_status=m.status_, certified=bool(m.certified_), selected_checkpoint=int(m.selected_checkpoint_),
               path_len=int(m.T_), selected_specs=[s["spec"].name() for s in m.steps_][:8],
               cert_rows=[dict(c=c["checkpoint"], ok=c["certified"], n_used=c["n_used"]) for c in m.certificate_],
               huber_delta=float(L.delta), tuned_cfg=best_cfg, shape_restricted=top is not None,
               time_s=dict(F=t_F, CRB=t_crb, retrain_HS=t_hs, retrain_HSV=t_hsv, tuned_HS=t_tune),
               status="ok", runtime_s=time.time() - t0, peak_memory_mb=peak_mb())
    return out


def units(level):
    return [dict(task=t, n_update=s, seed=r, level=level, test_id="E3-01", design_id=f"{t}|n={s}", replicate_id=r)
            for t in (TASKS[2:3] if level == "smoke" else TASKS) for s in SIZES[level] for r in range(SEEDS[level])]
