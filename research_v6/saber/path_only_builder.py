"""SABER path-only builder (spec §3.1, guide §2): fits ONE residual function G on S only.

API has NO X_V / y_V argument. Logic = V5 FrozenBaseCRB._build_path (read-only reference) with V removed:
full-learner K-fold cross-fitting on S, proposals ranked by OOF SNR, path length = argmin S-OOF Huber risk,
then G(x) = sum_t eta_t * clip(block_t(x), -H_t, H_t) over the selected prefix. Per-bin caps M_j from S only.
"""
from __future__ import annotations

import numpy as np
from sklearn.model_selection import KFold

from ecl.candidates import base_library, make_block, pair_library
from ecl.losses import HuberLoss

from research_v6.common.core import hash_array, hash_model


class SABERPathOnlyBuilder:
    def __init__(self, n_folds=3, max_steps=32, kinds=("CONST", "LIN", "SHAPE", "PAIR"), n_top_pair_features=6,
                 h_quantile=0.995, m_quantile=0.995, random_state=0, shape_features=None, n_min=30):
        self.n_folds, self.max_steps, self.kinds = n_folds, max_steps, tuple(kinds)
        self.n_top_pair_features, self.h_quantile, self.m_quantile = n_top_pair_features, h_quantile, m_quantile
        self.random_state, self.shape_features, self.n_min = random_state, shape_features, n_min

    # ---------------------------------------------------------------- public
    def fit_path(self, frozen_base, X_S, y_S, bin_S=None, n_bins=None):
        XS, yS = np.asarray(X_S, float), np.asarray(y_S, float)
        h0 = hash_model(frozen_base)
        self.base_ = frozen_base
        self.loss_ = HuberLoss.from_targets(yS)
        self._base_S = np.asarray(frozen_base.predict(XS), float).copy()
        folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
        self._fold_state = [dict(tr=tr, te=te, u_tr=self._base_S[tr].copy(), u_te=self._base_S[te].copy())
                            for tr, te in folds]
        uS = self._base_S.copy()
        path, curve = [], [self._oof_risk(yS)]
        for _ in range(self.max_steps):
            ranked = self._propose(XS, yS)
            if not ranked:
                break
            best = ranked[0]
            for st, (blk, H) in zip(self._fold_state, best["fold_blocks"]):
                st["u_tr"] = st["u_tr"] + self._step(blk, H, best["eta"], XS[st["tr"]])
                st["u_te"] = st["u_te"] + self._step(blk, H, best["eta"], XS[st["te"]])
            r = self.loss_.neg_gradient(yS, uS)
            blk = make_block(best["spec"], len(yS), XS.shape[1], self.random_state).fit(XS, r)
            H = float(np.quantile(np.abs(blk.predict(XS)), self.h_quantile)) + 1e-12
            s = self._step(blk, H, best["eta"], XS)
            if not (np.all(np.isfinite(s)) and np.isfinite(H)):
                break
            uS = uS + s
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=float(best["eta"])))
            curve.append(self._oof_risk(yS))
        T = int(np.argmin(curve))
        self.path_, self.curve_, self.T_ = path[:T], curve, T
        G_S = self.G(XS)
        self.caps_ = None
        if bin_S is not None:
            J = int(n_bins)
            caps, nS = np.zeros(J), np.zeros(J, int)
            for j in range(J):
                m = bin_S == j
                nS[j] = int(m.sum())
                if nS[j] >= self.n_min:
                    caps[j] = float(np.quantile(np.abs(G_S[m]), self.m_quantile))
            self.caps_, self.n_S_bin_ = caps, nS
        if hash_model(frozen_base) != h0:
            raise RuntimeError("frozen base model was mutated")
        self.G_S_hash_ = hash_array(G_S)
        return self

    def G(self, X):
        X = np.asarray(X, float)
        g = np.zeros(len(X))
        for st in self.path_:
            g = g + self._step(st["block"], st["H"], st["eta"], X)
        return g

    def signature(self):
        return dict(specs=[st["spec"].name() for st in self.path_], eta=[st["eta"] for st in self.path_],
                    H=[st["H"] for st in self.path_], T=self.T_, delta=float(self.loss_.delta),
                    caps=None if self.caps_ is None else [float(c) for c in self.caps_], G_S=self.G_S_hash_)

    # ---------------------------------------------------------------- internals (copied logic, V removed)
    @staticmethod
    def _step(blk, H, eta, X):
        return eta * np.clip(blk.predict(X), -H, H)

    def _oof_risk(self, yS):
        return sum(float(np.sum(self.loss_.loss(yS[st["te"]], st["u_te"]))) for st in self._fold_state) / len(yS)

    def _crossfit(self, spec, XS, yS):
        n = len(yS)
        oof, u_oof, blocks = np.zeros(n), np.zeros(n), []
        for st in self._fold_state:
            tr, te = st["tr"], st["te"]
            r = self.loss_.neg_gradient(yS[tr], st["u_tr"])
            blk = make_block(spec, len(tr), XS.shape[1], self.random_state).fit(XS[tr], r)
            H = float(np.quantile(np.abs(blk.predict(XS[tr])), self.h_quantile)) + 1e-12
            oof[te] = np.clip(blk.predict(XS[te]), -H, H)
            u_oof[te] = st["u_te"]
            blocks.append((blk, H))
        if not (np.all(np.isfinite(oof)) and all(np.isfinite(h) for _, h in blocks)):
            return None
        eta = self.loss_.line_search(yS, u_oof, oof)
        if eta <= 0:
            return None
        D = self.loss_.loss(yS, u_oof) - self.loss_.loss(yS, u_oof + eta * oof)
        mu, sd = float(D.mean()), float(D.std(ddof=1) + 1e-12)
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, fold_blocks=blocks)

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
        stats = [s for s in stats if s["mu"] > 0]
        return sorted(stats, key=lambda s: -s["snr"])
