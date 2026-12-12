"""EGC-TFM for binary classification (J2.1 / J3.2 binary sets): EGCClassifier (spec §15.8) whose fast system F
is a TFM *regressor* used in-context on the bounded Newton working residual w (same role as the kernel memory):
    u(x) = G(x) + F(x; X_S, w(y_S, G(X_S))),   w(y, G) = clip((y - p(G)) / max(p(1-p), 0.05), ±4).
A consolidation step changes the joint logit by  Delta_t = eta_t h_t + F(w_{t+1}) - F(w_t)  (two in-context calls),
which telescopes:  sum_{t<c} Delta_t = sum eta h + F(w_c) - F(w_0). As in EGC-TFM regression, proposals (ranking,
eta, OOF stopping curve) use the per-fold kernel memory as an S-only surrogate; the certified joint system on V uses
the TFM, evaluated in ONE batched call at w_0 and the geometric checkpoints only (D-007). Reference = memory-only
f0 + F(x; X_S, w(y_S, f0)) (I3). Caveat (D-012): unlike regression, the 0-step system is a TFM regressor on w, not
the stock TFM classifier; the stock classifier is reported as a baseline, the certificate is relative to f0 (+) F.
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split

from .candidates import make_block
from .core import geometric_checkpoints
from .egc_clf import EGCClassifier
from .losses import ClippedLogLoss
from .memory_tfm import TFMMemory


class EGCTFMClassifier(EGCClassifier):
    def __init__(self, memory="tabicl", memory_kwargs=None, **kw):
        self.memory = memory
        self.memory_kwargs = memory_kwargs or {}
        super().__init__(**kw)

    def _new_memory(self, Xc):
        return TFMMemory(Xc, backend=self.memory, seed=self.random_state, **self.memory_kwargs)

    def _G_cols(self, steps):
        G = np.full(len(self._yS), self.f0_)
        cols = [G]
        for s in steps:
            G = G + s["eta"] * s["hS"]
            cols.append(G)
        return cols

    def _F_at(self, Xq, steps, idx):
        Gs = self._G_cols(steps)
        R = np.column_stack([self._w(self._yS, Gs[c]) for c in idx])
        F = self.memory_.predict_residual(Xq, R)
        return {c: F[:, j] for j, c in enumerate(idx)}

    def _build_path(self, XS, yS, XV, kinds):
        self._init_folds(yS)
        G_S = np.full(len(yS), self.f0_)
        path, hVs, curve = [], [], [self._oof_risk(yS)]
        oof_traj = [self._joint_oof(yS)]
        for _ in range(self.max_steps):
            ranked = self._propose(XS, yS, kinds)
            if not ranked:
                break
            best = ranked[0]
            self._advance_folds(XS, best)
            r = self._target(yS, G_S)
            blk = make_block(best["spec"], len(yS), XS.shape[1], self.random_state).fit(XS, r)
            pS = blk.predict(XS)
            H = float(np.quantile(np.abs(pS), self.h_quantile)) + 1e-12
            hS = np.clip(pS, -H, H)
            hVs.append(np.clip(blk.predict(XV), -H, H))
            eta = best["eta"]
            G_S = G_S + eta * hS
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=eta, hS=hS,
                             snr_S=best["snr"], mu_S=best["mu"]))
            curve.append(self._oof_risk(yS))
            oof_traj.append(self._joint_oof(yS))
        T = int(np.argmin(curve))
        path, hVs = path[:T], hVs[:T]
        need = sorted({0, *(geometric_checkpoints(T) if self.mode == "baseline" else range(1, T + 1))})
        Fq = self._F_at(np.vstack([XS, XV]), path, need)
        nxt = [min(c for c in need if c >= t) for t in range(T + 1)]
        FS = {c: Fq[c][: len(yS)] for c in need}
        FV = {c: Fq[c][len(yS):] for c in need}
        incS = [p["eta"] * p["hS"] + FS[nxt[t + 1]] - FS[nxt[t]] for t, p in enumerate(path)]
        incV = [p["eta"] * hv + FV[nxt[t + 1]] - FV[nxt[t]] for t, (p, hv) in enumerate(zip(path, hVs))]
        self._uV0 = self.f0_ + FV[0]
        return dict(path=path, incV=incV, incS=incS, curve=curve, T=T, oof=np.vstack(oof_traj[: T + 1]))

    def fit(self, X, y):
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        if not np.all(np.isin(y, (0.0, 1.0))):
            raise ValueError("EGCTFMClassifier expects binary labels in {0, 1}")
        XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac,
                                          random_state=self.random_state, stratify=y)
        self._XS, self._yS = XS, yS
        self.loss_ = ClippedLogLoss()
        self.f0_ = self.loss_.init_score(yS)
        self._folds = list(StratifiedKFold(self.n_folds, shuffle=True,
                                           random_state=self.random_state).split(XS, yS))
        self._w0 = self._w(yS, np.full(len(yS), self.f0_))
        self.memory_ = self._new_memory(XS)
        self.steps_, self.certificate_, self.segments_ = [], [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        if len(self.families) != 1:
            raise ValueError("EGC-TFM supports one family")
        (k, kinds), = self.families.items()
        built = {k: self._build_path(XS, yS, XV, kinds)}
        self.family_ = k
        self.oof_curves_ = {k: built[k]["curve"]}
        self._cert_data = (built[k], yS, yV, self._uV0)
        self._certify_path(*self._cert_data)
        self.fit_time_ = time.time() - t0
        return self

    def decision_function(self, X, refit=False, memory=True, path=None):
        X = np.asarray(X, float)
        if refit:
            return self._predict_refit(X, memory)
        steps = self.path_ if path is not None else self.steps_
        segs = [(0, len(steps), np.inf)] if path is not None else self.segments_
        if not memory:
            G = np.full(len(X), self.f0_)
            for s in steps:
                G = G + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
            return G
        F = self._F_at(X, steps, sorted({0, *[a for a, _, _ in segs], *[b for _, b, _ in segs]}))
        u = self.f0_ + F[0]
        for a, b, M in segs:
            seg = F[b] - F[a]
            for t in range(a, b):
                s = steps[t]
                seg = seg + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
            u = u + np.clip(seg, -M, M)
        return u

    def refit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        self._rf_f0 = self.loss_.init_score(y)
        G = np.full(len(y), self._rf_f0)
        self._rf_steps = []
        for s in self.steps_:
            r = self._target(y, G)
            blk = make_block(s["spec"], len(y), X.shape[1], self.random_state).fit(X, r)
            pr = blk.predict(X)
            H = float(np.quantile(np.abs(pr), self.h_quantile)) + 1e-12
            G = G + s["eta"] * np.clip(pr, -H, H)
            self._rf_steps.append((blk, H, s["eta"]))
        self._rf_res = self._w(y, G)
        self._rf_mem = self._new_memory(X)
        return self

    def _predict_refit(self, X, memory=True):
        G = np.full(len(X), self._rf_f0)
        for blk, H, eta in self._rf_steps:
            G = G + eta * np.clip(blk.predict(X), -H, H)
        return G + (self._rf_mem.predict_residual(X, self._rf_res[:, None])[:, 0] if memory else 0.0)
