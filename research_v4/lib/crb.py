"""CRB — Certified Residual on a black-box Base (regression). V4 track E.

Port of ecl/egc_tfm_clf_offset.py (binary, fixed TFM logit offset) to regression with any base learner
(default LightGBM). ecl/ is not modified: CRB subclasses ecl.egc.EGC and reuses its proposal families, Huber loss,
line search, path construction rules and ECL's certification engine (_certify_path, MixtureBettingEProcess).

Joint system:  u(x) = b_S(x) + sum_t eta_t h_t(x)  (base held fixed, W = 0: a step changes u by eta*h exactly).
Reference (memory-only) system on V: b_S(X_V)  -> with 0 certified steps predict() IS the base fit on S.
No label leakage into proposals (I1/I2): every base value used as an offset for a point comes from a base whose
training rows exclude that point:
  fold k:  G_te = b_{S\\k}(X_k);  G_tr = inner cross-fit inside S\\k
  path:    G_S  = cross-fit inside S;   V: b_S(X_V);   y_V is read only by the e-process.
  refit:   targets on S∪V from a cross-fit; prediction base = b_{S∪V}  (not certified; reported only)
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import KFold, train_test_split

from ecl.candidates import make_block
from ecl.egc import EGC
from ecl.losses import HuberLoss


def lgb_base(seed=0, n_estimators=2000, learning_rate=0.05, num_leaves=31, es_frac=0.15, patience=100):
    """Base factory: LightGBM with early stopping on an inner split of its OWN context only."""
    def make(Xc, yc):
        import warnings
        import lightgbm as lgb
        warnings.filterwarnings("ignore", message=".*eval_set.*deprecated.*")
        n = len(yc)
        idx = np.random.default_rng(seed + 31).permutation(n)
        nv = max(int(round(es_frac * n)), 1)
        va, tr = idx[:nv], idx[nv:]
        m = lgb.LGBMRegressor(n_estimators=n_estimators, learning_rate=learning_rate, num_leaves=num_leaves,
                              num_threads=1, random_state=seed, verbose=-1, deterministic=True)
        m.fit(Xc[tr], yc[tr], eval_set=[(Xc[va], yc[va])], callbacks=[lgb.early_stopping(patience, verbose=False)])
        return lambda Xq: m.predict(np.asarray(Xq, float))
    return make


def lgb_full(X, y, seed=0):
    """Baseline LGB_full: same factory on all training rows."""
    return lgb_base(seed)(np.asarray(X, float), np.asarray(y, float))


class CRB(EGC):
    def __init__(self, base_factory=None, inner_folds=3, **kw):
        self.base_factory = base_factory
        self.inner_folds = inner_folds
        self.calls_ = 0
        super().__init__(**kw)

    # ------------------------------------------------------------------ base
    def _base(self, Xc, yc):
        self.calls_ += 1
        f = self.base_factory or lgb_base(self.random_state)
        return f(Xc, yc)

    def _crossfit_base(self, X, y):
        out = np.zeros(len(y))
        for a, b in KFold(self.inner_folds, shuffle=True, random_state=self.random_state + 7).split(X):
            out[b] = self._base(X[a], y[a])(X[b])
        return out

    # ------------------------------------------------------- proposal (joint)
    def _init_folds(self, yS):
        XS = self._XS
        XS32 = XS.astype(np.float32)
        self._fold_state = []
        for (tr, te), (Gtr, Gte) in zip(self._folds, self._fold_base):
            self._fold_state.append(dict(tr=tr, te=te, W=None, Xtr=XS[tr], Xte=XS[te], Xtr32=XS32[tr],
                                         Xte32=XS32[te], G_tr=Gtr.copy(), G_te=Gte.copy()))
        self._cache = None

    def _step_cache(self, yS):
        if self._cache is None:
            u0, res = np.zeros(len(yS)), []
            for st in self._fold_state:
                res.append(self.loss_.neg_gradient(yS[st["tr"]], st["G_tr"]))
                u0[st["te"]] = st["G_te"]
            L0 = self.loss_.loss(yS, u0)
            self._cache = dict(res=res, u0=u0, g0=u0, L0=L0, Lg0=L0)
        return self._cache

    def _joint_oof(self, yS):
        u = np.zeros(len(yS))
        for st in self._fold_state:
            u[st["te"]] = st["G_te"]
        return u

    def _crossfit(self, spec, XS, yS):
        n = len(yS)
        c = self._step_cache(yS)
        u0 = c["u0"]
        hte_all, blocks = np.zeros(n), []
        tree = spec.kind in ("SHAPE", "PAIR")
        for st, r in zip(self._fold_state, c["res"]):
            tr, te = st["tr"], st["te"]
            Xtr, Xte = (st["Xtr32"], st["Xte32"]) if tree else (st["Xtr"], st["Xte"])
            blk = make_block(spec, len(tr), XS.shape[1], self.random_state).fit(Xtr, r)
            p_tr = blk.predict(Xtr)
            H = float(np.quantile(np.abs(p_tr), self.h_quantile)) + 1e-12
            h_tr = np.clip(p_tr, -H, H)
            h_te = np.clip(blk.predict(Xte), -H, H)
            hte_all[te] = h_te
            blocks.append((blk, H, h_tr, h_te))
        eta = self.loss_.line_search(yS, u0, hte_all)
        if eta <= 0:
            return None
        D = c["L0"] - self.loss_.loss(yS, u0 + eta * hte_all)
        mu, sd = float(D.mean()), float(D.std(ddof=1) + 1e-12)
        if mu <= self.gamma:  # must improve the joint system out-of-fold
            return None
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, D=D, fold_blocks=blocks)

    def _build_path(self, XS, yS, XV, kinds):
        self._init_folds(yS)
        G_S = self._bS.copy()
        path, incV, incS, curve = [], [], [], [self._oof_risk(yS)]
        oof_traj = [self._joint_oof(yS)]
        for _ in range(self.max_steps):
            ranked = self._propose(XS, yS, kinds)
            if not ranked:
                break
            best = ranked[0]
            self._advance_folds(XS, best)
            blk = make_block(best["spec"], len(yS), XS.shape[1], self.random_state).fit(
                XS, self.loss_.neg_gradient(yS, G_S))
            pS = blk.predict(XS)
            H = float(np.quantile(np.abs(pS), self.h_quantile)) + 1e-12
            hS, hV = np.clip(pS, -H, H), np.clip(blk.predict(XV), -H, H)
            eta = best["eta"]
            G_S = G_S + eta * hS
            incS.append(eta * hS)
            incV.append(eta * hV)
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=eta, snr_S=best["snr"], mu_S=best["mu"]))
            curve.append(self._oof_risk(yS))
            oof_traj.append(self._joint_oof(yS))
        T = int(np.argmin(curve))
        return dict(path=path[:T], incV=incV[:T], incS=incS[:T], curve=curve, T=T,
                    oof=np.vstack(oof_traj[: T + 1]))

    # ------------------------------------------------------------------- fit
    def fit(self, X, y):
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac, random_state=self.random_state)
        self._XS, self._yS = XS, yS
        self.loss_ = HuberLoss.from_targets(yS)
        self.f0_ = self.loss_.init_score(yS)
        self._folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
        # base values: everything below reads (X_S, y_S) only
        self._fold_base = [(self._crossfit_base(XS[tr], yS[tr]), self._base(XS[tr], yS[tr])(XS[te]))
                           for tr, te in self._folds]
        self._bS = self._crossfit_base(XS, yS)
        self.memory_ = self._base(XS, yS)          # b_S
        uV0 = self.memory_(XV)                      # reference = base fit on S
        self.steps_, self.certificate_, self.segments_ = [], [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        built = {k: self._build_path(XS, yS, XV, kinds) for k, kinds in self.families.items()}
        self.family_ = min(built, key=lambda k: min(built[k]["curve"]))
        self.oof_curves_ = {k: v["curve"] for k, v in built.items()}
        self.n_proposed_ = len(built[self.family_]["path"])
        self._cert_data = (built[self.family_], yS, yV, uV0)
        self._certify_path(*self._cert_data)
        self.fit_time_ = time.time() - t0
        return self

    # --------------------------------------------------------------- predict
    def _G(self, X, steps):
        G = np.zeros(len(X))
        for s in steps:
            G = G + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
        return G

    def predict(self, X, refit=False, memory=True, path=None):
        """memory=False: lesion (f0 + G only). path=...: the uncertified proposed path (lesion of certification)."""
        X = np.asarray(X, float)
        if refit:
            return self._predict_refit(X, memory)
        steps = self.path_ if path is not None else self.steps_
        segs = [(0, len(steps), np.inf)] if path is not None else self.segments_
        u = self.memory_(X) if memory else np.full(len(X), self.f0_)
        for a, b, M in segs:
            seg = self._G(X, steps[a:b])
            u = u + (np.clip(seg, -M, M) if memory else seg)
        return u

    def base_only(self, X):
        return self.memory_(np.asarray(X, float))

    def refit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        G = self._crossfit_base(X, y)
        self._rf_f0 = self.loss_.init_score(y)
        self._rf_steps = []
        for s in self.steps_:
            blk = make_block(s["spec"], len(y), X.shape[1], self.random_state).fit(X, self.loss_.neg_gradient(y, G))
            pr = blk.predict(X)
            H = float(np.quantile(np.abs(pr), self.h_quantile)) + 1e-12
            G = G + s["eta"] * np.clip(pr, -H, H)
            self._rf_steps.append((blk, H, s["eta"]))
        self._rf_base = self._base(X, y)
        return self

    def _predict_refit(self, X, memory=True):
        G = np.zeros(len(X))
        for blk, H, eta in self._rf_steps:
            G = G + eta * np.clip(blk.predict(X), -H, H)
        return G + (self._rf_base(X) if memory else self._rf_f0)
