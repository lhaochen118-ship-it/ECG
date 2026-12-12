"""EGC-TFM: EGC whose fast system F is a tabular foundation model used in-context (J2.0 / J2.1 / J3.2).

What changes w.r.t. ecl.egc.EGC (kernel memory):
  * the joint system that is CERTIFIED on V uses the TFM memory:  u = G + F_TFM(x; X_S, y_S - G(X_S)), with the
    general change of a consolidation step (two in-context calls, spec §15.3)
        Delta_t(x) = eta_t h_t(x) + F(x; X_S, r_{t+1}) - F(x; X_S, r_t),   r_t = y_S - G_t(X_S);
    the reference system is memory-only  f0 + F_TFM(x; X_S, y_S - f0)  (invariant I3);
  * the PROPOSAL engine (ranking blocks, choosing eta, the OOF stopping curve) keeps the per-fold kernel memory as a
    cheap surrogate of F. It is built from S only, so validity is untouched (I1, I2: nothing reads y_V; the
    certificate is computed on V with the true TFM joint system). Rationale: G1d requires cost <= 10 x TFM; with
    the surrogate a fit costs ONE batched TFM forward over S∪V with only the label columns the certifier reads
    (r_0 and the geometric checkpoints, by telescoping) + 1 column for the default refit predictor (D-007).
  * with 0 certified steps the predictor is exactly f0 + F(x; S, y_S - f0) = TFM(x | S, y_S) (TFMs standardise
    the target, so a constant shift is exact) and the default refit predictor is TFM(x | S∪V, y): J2.0 checks both.
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import KFold, train_test_split

from .candidates import make_block
from .core import geometric_checkpoints
from .egc import EGC
from .losses import HuberLoss
from .memory_tfm import TFMMemory


class EGCTFM(EGC):
    def __init__(self, memory="tabicl", memory_kwargs=None, **kw):
        self.memory = memory
        self.memory_kwargs = memory_kwargs or {}
        super().__init__(**kw)

    def _new_memory(self, Xc):
        return TFMMemory(Xc, backend=self.memory, seed=self.random_state, **self.memory_kwargs)

    # ------------------------------------------------------------------ path (proposals on the kernel surrogate)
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
            r = self.loss_.neg_gradient(yS, G_S)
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
        # Certification quantities with the TFM joint system. The cumulative change telescopes,
        #   sum_{t<c} Delta_t = sum_{t<c} eta_t h_t + F(r_c) - F(r_0),
        # so F is needed only at r_0 and at the checkpoints the certifier reads (baseline mode: geometric
        # checkpoints, ~log2 T + 2 label columns instead of T + 1; D-007). One batched call.
        need = sorted({0, *(geometric_checkpoints(T) if self.mode == "baseline" else range(1, T + 1))})
        Fq = self._F_at(np.vstack([XS, XV]), path, need)
        # F~_t := F at the smallest needed index >= t; exact at every checkpoint, never read elsewhere
        nxt = [min(c for c in need if c >= t) for t in range(T + 1)]
        FS = {c: Fq[c][: len(yS)] for c in need}
        FV = {c: Fq[c][len(yS):] for c in need}
        incS = [p["eta"] * p["hS"] + FS[nxt[t + 1]] - FS[nxt[t]] for t, p in enumerate(path)]
        incV = [p["eta"] * hv + FV[nxt[t + 1]] - FV[nxt[t]] for t, (p, hv) in enumerate(zip(path, hVs))]
        self._uV0 = self.f0_ + FV[0]
        return dict(path=path, incV=incV, incS=incS, curve=curve, T=T, oof=np.vstack(oof_traj[: T + 1]))

    def _residual_columns(self, steps):
        G = np.full(len(self._yS), self.f0_)
        cols = [self._yS - G]
        for s in steps:
            G = G + s["eta"] * s["hS"]
            cols.append(self._yS - G)
        return np.column_stack(cols)

    def _F_at(self, Xq, steps, idx):
        """{c: F(Xq; X_S, y_S - G_c(X_S))} for the requested path indices only (one batched TFM call)."""
        R = self._residual_columns(steps)[:, idx]
        F = self.memory_.predict_residual(Xq, R)
        return {c: F[:, j] for j, c in enumerate(idx)}

    # ------------------------------------------------------------------ fit
    def fit(self, X, y):
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac, random_state=self.random_state)
        self._XS, self._yS = XS, yS
        self.loss_ = HuberLoss.from_targets(yS)
        self.f0_ = self.loss_.init_score(yS)
        self._folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
        self.memory_ = self._new_memory(XS)
        self.steps_, self.certificate_, self.segments_ = [], [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        if len(self.families) != 1:
            raise ValueError("EGC-TFM supports one family (the reference uses the single 'additive' family)")
        (k, kinds), = self.families.items()
        built = {k: self._build_path(XS, yS, XV, kinds)}
        self.family_ = k
        self.oof_curves_ = {k: built[k]["curve"]}
        self._cert_data = (built[k], yS, yV, self._uV0)
        self._certify_path(*self._cert_data)
        self.fit_time_ = time.time() - t0
        return self

    # ------------------------------------------------------------------ predict
    def predict(self, X, refit=False, memory=True, path=None):
        X = np.asarray(X, float)
        if refit:
            return self._predict_refit(X, memory)
        steps = self.path_ if path is not None else self.steps_
        segs = [(0, len(steps), np.inf)] if path is not None else self.segments_
        G = np.full(len(X), self.f0_)
        if not memory:
            for s in steps:
                G = G + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
            return G
        F = self._F_at(X, steps, sorted({0, *[a for a, _, _ in segs], *[b for _, b, _ in segs]}))
        u = self.f0_ + F[0]
        for a, b, M in segs:                  # telescoped: sum_{a<=t<b} Delta_t = sum eta h + F_b - F_a
            seg = F[b] - F[a]
            for t in range(a, b):
                s = steps[t]
                seg = seg + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
            u = u + np.clip(seg, -M, M)
        return u

    def refit(self, X, y):
        """Replay consolidated structure on S∪V and re-condition the TFM memory on all data (not certified)."""
        X, y = np.asarray(X, float), np.asarray(y, float)
        self._rf_f0 = float(np.median(y))
        G = np.full(len(y), self._rf_f0)
        self._rf_steps = []
        for s in self.steps_:
            r = self.loss_.neg_gradient(y, G)
            blk = make_block(s["spec"], len(y), X.shape[1], self.random_state).fit(X, r)
            H = float(np.quantile(np.abs(blk.predict(X)), self.h_quantile)) + 1e-12
            G = G + s["eta"] * np.clip(blk.predict(X), -H, H)
            self._rf_steps.append((blk, H, s["eta"]))
        self._rf_mem = self._new_memory(X)
        self._rf_res = y - G
        return self

    def _predict_refit(self, X, memory=True):
        G = np.full(len(X), self._rf_f0)
        for blk, H, eta in self._rf_steps:
            G = G + eta * np.clip(blk.predict(X), -H, H)
        return G + (self._rf_mem.predict_residual(X, self._rf_res)[:, 0] if memory else 0.0)
