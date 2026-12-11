"""Evidence-Certified Learning (ECL) v1.0 - reference implementation.

Two engines:
  * Proposal engine (uses S only): cross-fitted, signal-to-noise ranked choice
    among heterogeneous inductive-bias blocks (candidates.py).
  * Certification engine (uses V only): anytime-valid betting e-processes
    (evalue.py) certify that a model change lowers population risk by > gamma.

Protocols (Section 15/16 of the plan):
  * "path"  : pre-commit a greedy path on S, then certify checkpoints on V in a
              fixed sequence, each at level alpha (Theorem 2, default).
  * "fresh" : adaptive choice; every test consumes fresh V points (Theorem 3).
  * "reuse" : adaptive choice; V reused, levels alpha/(A_max L^a) (Theorem 4).
This file is a readable reference, not an optimized implementation.
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import KFold, StratifiedKFold, train_test_split

from .candidates import Spec, base_library, make_block, pair_library
from .evalue import (DEFAULT_GRID, MixtureBettingEProcess, expected_log_growth,
                     log_threshold, reuse_level, uniform_level)
from .losses import ClippedLogLoss, ClippedSquaredLoss, HuberLoss


DEFAULT_FAMILIES = {
    "additive": ("CONST", "LIN", "SHAPE", "PAIR"),
    "all": ("CONST", "LIN", "SHAPE", "PAIR", "TREE", "GBLOCK", "RFF"),
}


def geometric_checkpoints(T: int):
    cps, c = [], 1
    while c < T:
        cps.append(c)
        c *= 2
    if T >= 1:
        cps.append(T)
    return cps


class ECL:
    def __init__(self, task="regression", alpha=0.05, gamma=0.0, protocol="path",
                 val_frac=0.4, n_folds=3, max_steps=64, mode="baseline",
                 schedule="evidence", rho=3.0, m_quantile=0.995,
                 L=5, n_tests_max=30, families=None, adaptive_family="all",
                 n_top_pair_features=6, h_quantile=0.995, loss=None, random_state=0,
                 verbose=False):
        self.task, self.alpha, self.gamma = task, alpha, gamma
        self.protocol, self.val_frac, self.n_folds = protocol, val_frac, n_folds
        self.max_steps, self.mode, self.L, self.n_tests_max = max_steps, mode, L, n_tests_max
        self.schedule, self.rho, self.m_quantile = schedule, rho, m_quantile
        self.families = dict(DEFAULT_FAMILIES if families is None else families)
        self.adaptive_family, self.n_top_pair_features = adaptive_family, n_top_pair_features
        self.h_quantile, self.loss_name, self.random_state = h_quantile, loss, random_state
        self.verbose = verbose

    # ------------------------------------------------------------------ setup
    def _make_loss(self, yS):
        name = self.loss_name or ("huber" if self.task == "regression" else "logloss")
        if name == "huber":
            return HuberLoss.from_targets(yS)
        if name == "sq":
            return ClippedSquaredLoss.from_targets(yS)
        if name == "logloss":
            return ClippedLogLoss()
        raise ValueError(name)

    def _split(self, X, y):
        strat = y if self.task == "classification" else None
        return train_test_split(X, y, test_size=self.val_frac, random_state=self.random_state,
                                stratify=strat)

    # --------------------------------------------------------------- proposal
    # Honest cross-fitted proposal: every fold k keeps its own model f^(-k),
    # fitted on S minus fold k through ALL previous steps, so the out-of-fold
    # improvement D_i of a candidate is measured on points never used to fit
    # any part of f^(-k) (no in-sample leakage through earlier steps).
    def _init_folds(self, yS):
        self._fold_state = [dict(tr=tr, te=te, u_tr=np.full(len(tr), self.f0_),
                                 u_te=np.full(len(te), self.f0_)) for tr, te in self._folds]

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
        eta = self.loss_.line_search(yS, u_oof, oof)
        if eta <= 0:
            return None
        D = self.loss_.loss(yS, u_oof) - self.loss_.loss(yS, u_oof + eta * oof)
        mu, sd = float(D.mean()), float(D.std(ddof=1) + 1e-12)
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, D=D, fold_blocks=blocks)

    def _advance_folds(self, XS, stat):
        for st, (blk, H) in zip(self._fold_state, stat["fold_blocks"]):
            st["u_tr"] = st["u_tr"] + self._step(blk, H, stat["eta"], XS[st["tr"]])
            st["u_te"] = st["u_te"] + self._step(blk, H, stat["eta"], XS[st["te"]])

    def _oof_vector(self, n):
        v = np.zeros(n)
        for st in self._fold_state:
            v[st["te"]] = st["u_te"]
        return v

    def _oof_risk(self, yS):
        tot = 0.0
        for st in self._fold_state:
            tot += float(np.sum(self.loss_.loss(yS[st["te"]], st["u_te"])))
        return tot / len(yS)

    def _propose(self, XS, yS, kinds):
        d = XS.shape[1]
        stats = [s for s in (self._crossfit(sp, XS, yS) for sp in base_library(d, kinds))
                 if s is not None]
        if "PAIR" in kinds:
            shapes = sorted([s for s in stats if s["spec"].kind == "SHAPE"],
                            key=lambda s: -s["snr"])
            top = [s["spec"].features[0] for s in shapes[: self.n_top_pair_features]]
            if len(top) >= 2:
                stats += [s for s in (self._crossfit(sp, XS, yS) for sp in pair_library(top))
                          if s is not None]
        stats = [s for s in stats if s["mu"] > self.gamma]
        return sorted(stats, key=lambda s: -s["snr"])

    def _fit_block(self, spec, XS, yS, uS):
        r = self.loss_.neg_gradient(yS, uS)
        blk = make_block(spec, len(yS), XS.shape[1], self.random_state).fit(XS, r)
        H = float(np.quantile(np.abs(blk.predict(XS)), self.h_quantile)) + 1e-12
        return blk, H

    @staticmethod
    def _step(blk, H, eta, X):
        return eta * np.clip(blk.predict(X), -H, H)

    def _z(self, yV, u_old, u_new, max_move):
        B = self.loss_.diff_bound(max_move) + self.gamma
        D = self.loss_.loss(yV, u_old) - self.loss_.loss(yV, u_new)
        return (D - self.gamma) / B, B

    # ------------------------------------------------------------------- fit
    def fit(self, X, y):
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        XS, XV, yS, yV = self._split(X, y)
        self.loss_ = self._make_loss(yS)
        self.f0_ = self.loss_.init_score(yS)
        kf = (StratifiedKFold if self.task == "classification" else KFold)(
            self.n_folds, shuffle=True, random_state=self.random_state)
        self._folds = list(kf.split(XS, yS))
        self.steps_, self.certificate_ = [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        uS, uV = np.full(len(yS), self.f0_), np.full(len(yV), self.f0_)
        if self.protocol == "path":
            self._fit_path(XS, yS, XV, yV, uS, uV)
        elif self.protocol in ("fresh", "reuse"):
            self._fit_adaptive(XS, yS, XV, yV, uS, uV)
        else:
            raise ValueError(self.protocol)
        self.fit_time_ = time.time() - t0
        return self

    def _build_path(self, XS, yS, XV, kinds):
        """Greedy S-only path; returns steps, V-increments and the OOF risk curve."""
        self._init_folds(yS)
        uS = np.full(len(yS), self.f0_)
        path, incV, incS, curve = [], [], [], [self._oof_risk(yS)]
        oof_traj = [self._oof_vector(len(yS))]
        for _ in range(self.max_steps):
            ranked = self._propose(XS, yS, kinds)
            if not ranked:
                break
            best = ranked[0]
            self._advance_folds(XS, best)
            blk, H = self._fit_block(best["spec"], XS, yS, uS)
            stepS = self._step(blk, H, best["eta"], XS)
            uS = uS + stepS
            incS.append(stepS)
            incV.append(self._step(blk, H, best["eta"], XV))
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=best["eta"],
                             snr_S=best["snr"], mu_S=best["mu"]))
            curve.append(self._oof_risk(yS))
            oof_traj.append(self._oof_vector(len(yS)))
        T = int(np.argmin(curve))  # S-side stopping at the honest OOF minimum
        return dict(path=path[:T], incV=incV[:T], incS=incS[:T], curve=curve, T=T,
                    oof=np.vstack(oof_traj[: T + 1]))

    def _fit_path(self, XS, yS, XV, yV, uS, uV):
        built = {name: self._build_path(XS, yS, XV, kinds) for name, kinds in self.families.items()}
        # Family choice uses S only (OOF risk), so it does not touch V's validity.
        self.family_ = min(built, key=lambda k: min(built[k]["curve"]))
        self.oof_curves_ = {k: v["curve"] for k, v in built.items()}
        self._cert_data = (built[self.family_], yS, yV, uV)
        self._certify_path(*self._cert_data)

    def recertify(self, mode):
        """Return a copy certified under another mode, reusing the same S-path."""
        import copy
        other = copy.copy(self)
        other.mode, other.certificate_ = mode, []
        other._certify_path(*self._cert_data)
        return other

    def _certify_path(self, bp, yS, yV, uV):
        path = self.path_ = bp["path"]
        T = len(path)
        cumV = np.cumsum(np.vstack(bp["incV"]), axis=0) if T else np.zeros((0, len(yV)))
        cumS = np.cumsum(np.vstack(bp["incS"]), axis=0) if T else np.zeros((0, len(yS)))
        zero_V, zero_S = np.zeros(len(yV)), np.zeros(len(yS))
        cV = lambda c: cumV[c - 1] if c > 0 else zero_V
        cS = lambda c: cumS[c - 1] if c > 0 else zero_S
        self.segments_ = []
        if self.mode == "monotone":
            # Fixed-sequence certification of macro-steps, each at level alpha (Theorem 2).
            thr = log_threshold(self.alpha)
            prev, chainV = 0, uV.copy()
            while prev < T:
                c, M = self._next_checkpoint(bp["oof"], cS, prev, T, yS, thr, len(yV))
                if c is None:
                    break
                u_new = chainV + np.clip(cV(c) - cV(prev), -M, M)
                z, B = self._z(yV, chainV, u_new, M)
                ok, n_used, lw = MixtureBettingEProcess().run(z, thr)
                self.certificate_.append(dict(segment=(prev, c), certified=ok, n_used=n_used,
                                              log_e=lw, log_threshold=thr, B=B, M=M,
                                              mean_D_V=float(np.mean(z) * B + self.gamma)))
                if not ok:
                    break
                self.segments_.append((prev, c, M))
                chainV, prev = u_new, c
            self.steps_ = path[:prev]
        else:
            # Baseline mode: every checkpoint vs f0, Bonferroni over checkpoints;
            # pick the certified checkpoint with the lowest V loss (all certified
            # claims hold simultaneously with prob >= 1 - alpha).
            cps = geometric_checkpoints(T)
            thr = log_threshold(self.alpha / max(len(cps), 1))
            best_c, best_loss = 0, np.inf
            for c in cps:
                M = float(np.quantile(np.abs(cS(c)), self.m_quantile)) + 1e-12
                u_new = uV + np.clip(cV(c), -M, M)
                z, B = self._z(yV, uV, u_new, M)
                ok, n_used, lw = MixtureBettingEProcess().run(z, thr)
                vloss = float(np.mean(self.loss_.loss(yV, u_new)))
                self.certificate_.append(dict(segment=(0, c), certified=ok, n_used=n_used, log_e=lw,
                                              log_threshold=thr, B=B, M=M, V_loss=vloss))
                if ok and vloss < best_loss:
                    best_c, best_loss, best_M = c, vloss, M
            if best_c > 0:
                self.segments_.append((0, best_c, best_M))
            self.steps_ = path[:best_c]

    def _next_checkpoint(self, oof, cS, prev, T, yS, thr, nV):
        """Smallest c > prev whose S-predicted V log-growth reaches rho*log(1/alpha)."""
        cands = range(prev + 1, T + 1)
        if self.schedule == "geometric":
            cands = [c for c in geometric_checkpoints(T) if c > prev]
        last = None
        for c in cands:
            M = float(np.quantile(np.abs(cS(c) - cS(prev)), self.m_quantile)) + 1e-12
            last = (c, M)
            if self.schedule == "geometric":
                return c, M
            D = self.loss_.loss(yS, oof[prev]) - self.loss_.loss(yS, oof[prev] + np.clip(oof[c] - oof[prev], -M, M))
            B = self.loss_.diff_bound(M) + self.gamma
            g = expected_log_growth((D - self.gamma) / B)
            if g * nV >= self.rho * thr:
                return c, M
        return (None, None)

    def _fit_adaptive(self, XS, yS, XV, yV, uS, uV):
        kinds = self.families[self.adaptive_family]
        self.segments_ = []
        self._init_folds(yS)
        p, tau, a = 0, 0, 1
        K = len(DEFAULT_GRID)
        for _ in range(self.max_steps):
            if self.protocol == "fresh" and tau >= self.n_tests_max:
                break
            ranked = self._propose(XS, yS, kinds)[: self.L]
            accepted = False
            for j, st in enumerate(ranked, start=1):
                blk, H = self._fit_block(st["spec"], XS, yS, uS)
                stepV = self._step(blk, H, st["eta"], XV)
                move = st["eta"] * H
                if self.protocol == "fresh":
                    if tau >= self.n_tests_max:
                        break
                    level = uniform_level(self.alpha, self.n_tests_max)
                    thr = log_threshold(level)
                    B = self.loss_.diff_bound(move) + self.gamma
                    g = expected_log_growth((st["D"] - self.gamma) / B)
                    if g <= 0:
                        continue
                    m_hat = int(np.ceil((thr + np.log(K)) / g))
                    remaining = len(yV) - p
                    if m_hat > remaining:
                        continue  # not certifiable with the evidence left; no alpha spent
                    budget = min(remaining, 3 * m_hat)
                    sl = slice(p, p + budget)
                    z, B = self._z(yV[sl], uV[sl], uV[sl] + stepV[sl], move)
                    ok, n_used, lw = MixtureBettingEProcess().run(z, thr)
                    p += n_used
                    tau += 1
                else:  # reuse
                    level = reuse_level(self.alpha, a, self.L, self.max_steps)
                    thr = log_threshold(level)
                    z, B = self._z(yV, uV, uV + stepV, move)
                    ok, n_used, lw = MixtureBettingEProcess().run(z, thr)
                self.certificate_.append(dict(round=a, rank=j, spec=st["spec"].name(), certified=ok,
                                              n_used=n_used, log_e=lw, log_threshold=thr, B=B))
                if ok:
                    self._advance_folds(XS, st)
                    uS = uS + self._step(blk, H, st["eta"], XS)
                    uV = uV + stepV
                    self.steps_.append(dict(spec=st["spec"], block=blk, H=H, eta=st["eta"],
                                            snr_S=st["snr"], mu_S=st["mu"]))
                    k = len(self.steps_)
                    self.segments_.append((k - 1, k, move))
                    accepted = True
                    a += 1
                    break
            if not accepted:
                break
        self.n_V_used_ = p

    # --------------------------------------------------------------- predict
    def decision_function(self, X, refit=False):
        X = np.asarray(X, float)
        steps = self.refit_steps_ if refit else self.steps_
        segs = self.refit_segments_ if refit else self.segments_
        u = np.full(X.shape[0], self.refit_f0_ if refit else self.f0_)
        for a, b, M in segs:  # certified macro-steps, each clipped to [-M, M]
            seg = np.zeros(X.shape[0])
            for s in steps[a:b]:
                seg += self._step(s["block"], s["H"], s["eta"], X)
            u += np.clip(seg, -M, M)
        return u

    def predict(self, X, refit=False):
        u = self.decision_function(X, refit)
        if self.task == "classification":
            return (u > 0).astype(int)
        return self.loss_.output(u)

    def predict_proba(self, X, refit=False):
        p = self.loss_.prob(self.decision_function(X, refit))
        return np.column_stack([1 - p, p])

    def refit(self, X, y):
        """Replay the certified structure on all data (Hypothesis H-REFIT; not certified)."""
        X, y = np.asarray(X, float), np.asarray(y, float)
        self.refit_f0_ = self.loss_.init_score(y)
        u = np.full(len(y), self.refit_f0_)
        self.refit_steps_, self.refit_segments_ = [], []
        for a, b, _ in self.segments_:
            seg = np.zeros(len(y))
            for s in self.steps_[a:b]:
                blk, H = self._fit_block(s["spec"], X, y, u + seg)
                seg += self._step(blk, H, s["eta"], X)
                self.refit_steps_.append(dict(spec=s["spec"], block=blk, H=H, eta=s["eta"]))
            M = float(np.quantile(np.abs(seg), self.m_quantile)) + 1e-12
            self.refit_segments_.append((a, b, M))
            u = u + np.clip(seg, -M, M)
        return self

    def certified_core(self):
        """Monotone (step-wise) certificate on the same S-path and V.
        If reported together with the baseline-mode certificate as simultaneous
        claims, fit with alpha/2 (union bound over the two claims)."""
        return self if self.mode == "monotone" else self.recertify("monotone")

    def structure(self):
        return [s["spec"].name() for s in self.steps_]
