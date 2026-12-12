"""EGC — Evidence-Gated Consolidation (V2.0 reference implementation, regression).

Two complementary systems (Go-CLS inspired, Sun et al. 2023):
  * FAST system  F: non-parametric episodic memory over the context S (here kernel ridge
    "memory" with fixed RBF kernel; in the full plan: TabPFN/TabICL in-context predictor).
    F always models the residual y - G(x) of the slow system.
  * SLOW system  G: consolidated, structured knowledge = sum of inductive-bias blocks
    (constant, linear, univariate shapes, pairwise surfaces; optional programs from LLMs).
  * GATE: a regularity h moves from memory into G only if an anytime-valid e-process on V
    certifies that the JOINT system improves:  R(G+h (+) F') < R(G (+) F) - gamma.
Joint predictor:  u(x) = G(x) + W(x) [y_ctx - G(X_ctx)],  W(x) = k(x, X_ctx)(K + lam I)^-1.
Consolidating h changes the joint prediction by  Delta(x) = h(x) - W(x) h(X_ctx).
Novelty gating (v2): W(x) is scaled by s(x)=min(1, mean_j k(x,x_j)/q05) so that memory fades
for unfamiliar queries and the consolidated G alone extrapolates (hippocampal novelty analogue).
Proposal ranking mixes joint OOF gain with stand-alone gain of G (beta), but a block must
still improve the joint system out-of-fold; certification is unchanged (joint system on V).
Validity reuses the ECL certification engine (Theorems 1-5): every object is built from S.
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import KFold, train_test_split

from .candidates import base_library, make_block, pair_library
from .core import ECL
from .losses import HuberLoss


def _rbf(A, B, gamma):
    a2 = np.sum(A * A, 1)[:, None]
    b2 = np.sum(B * B, 1)[None, :]
    return np.exp(-gamma * np.maximum(a2 + b2 - 2 * A @ B.T, 0.0))


class KernelMemory:
    """Fixed-kernel ridge smoother: residual r on context -> W(x) r. Fitted once on S."""

    def __init__(self, Xc, y0, lam_grid=(1e-3, 1e-2, 1e-1, 1.0, 10.0), seed=0, familiarity=True):
        self.mu = np.nanmean(Xc, 0)
        self.sd = np.nanstd(Xc, 0) + 1e-12
        Z = self._z(Xc)
        rng = np.random.default_rng(seed)
        sub = Z[rng.choice(len(Z), min(500, len(Z)), replace=False)]
        d2 = np.sum((sub[:, None, :] - sub[None, :, :]) ** 2, -1)
        self.gamma = 1.0 / max(np.median(d2[d2 > 0]), 1e-12)
        self.Zc = Z
        K = _rbf(Z, Z, self.gamma)
        evals, evecs = np.linalg.eigh(K)
        r = y0 - y0.mean()
        best = None
        for lam in lam_grid:  # closed-form LOO for kernel ridge
            Hd = np.einsum("ij,j,ij->i", evecs, evals / (evals + lam), evecs)
            fit = evecs @ ((evals / (evals + lam)) * (evecs.T @ r))
            loo = np.mean(((r - fit) / np.maximum(1 - Hd, 1e-6)) ** 2)
            if best is None or loo < best[0]:
                best = (loo, lam)
        self.lam = best[1]
        self.A = evecs @ np.diag(1.0 / (evals + self.lam)) @ evecs.T
        self.familiarity = familiarity
        self.q = float(np.quantile(K.mean(1), 0.05))  # in-support familiarity threshold (context only)

    def _z(self, X):
        return np.nan_to_num((np.asarray(X, float) - self.mu) / self.sd)

    def weights(self, Xq):
        Kq = _rbf(self._z(Xq), self.Zc, self.gamma)
        W = Kq @ self.A
        if self.familiarity:  # novelty-gated retrieval: memory fades for unfamiliar queries
            s = np.clip(Kq.mean(1) / self.q, 0.0, 1.0)
            W = W * s[:, None]
        return W


class EGC(ECL):
    """Evidence-Gated Consolidation. Reuses ECL's certification engine (_certify_path)."""

    def __init__(self, alpha=0.05, gamma=0.0, mode="baseline", schedule="evidence", rho=3.0,
                 val_frac=0.4, n_folds=3, max_steps=32, families=None, n_top_pair_features=6,
                 h_quantile=0.995, m_quantile=0.995, beta=0.5, familiarity=True, random_state=0,
                 naive_oof=False):
        self.beta = beta
        self.naive_oof = naive_oof  # J2.2 ablation: proposals scored in-sample (memory sees the point it predicts)
        self.familiarity = familiarity  # novelty-gated memory retrieval
        super().__init__(task="regression", alpha=alpha, gamma=gamma, protocol="path",
                         val_frac=val_frac, n_folds=n_folds, max_steps=max_steps, mode=mode,
                         schedule=schedule, rho=rho,
                         families=families or {"additive": ("CONST", "LIN", "SHAPE", "PAIR")},
                         n_top_pair_features=n_top_pair_features, h_quantile=h_quantile,
                         m_quantile=m_quantile, loss="huber", random_state=random_state)

    # ------------------------------------------------------------- proposal (joint system)
    def _init_folds(self, yS):
        XS = self._XS
        XS32 = XS.astype(np.float32)  # tree blocks cast to float32 anyway: cast once per fit
        self._fold_state = []
        for tr, te in self._folds:
            mem = KernelMemory(XS[tr], yS[tr], seed=self.random_state, familiarity=self.familiarity)
            self._fold_state.append(dict(tr=tr, te=te, W=mem.weights(XS[te]),
                                         Xtr=XS[tr], Xte=XS[te], Xtr32=XS32[tr], Xte32=XS32[te],
                                         G_tr=np.full(len(tr), self.f0_),
                                         G_te=np.full(len(te), self.f0_)))
        self._cache = None

    def _step_cache(self, yS):
        """Per-step quantities shared by every candidate (residual, joint OOF prediction)."""
        if self._cache is None:
            u0, g0 = np.zeros(len(yS)), np.zeros(len(yS))
            res = []
            for st in self._fold_state:
                tr, te = st["tr"], st["te"]
                res.append(self.loss_.neg_gradient(yS[tr], st["G_tr"]))
                u0[te] = st["G_te"] + st["W"] @ (yS[tr] - st["G_tr"])
                g0[te] = st["G_te"]
            self._cache = dict(res=res, u0=u0, g0=g0, L0=self.loss_.loss(yS, u0), Lg0=self.loss_.loss(yS, g0))
        return self._cache

    def _joint_oof(self, yS):
        u = np.zeros(len(yS))
        for st in self._fold_state:
            u[st["te"]] = st["G_te"] + st["W"] @ (yS[st["tr"]] - st["G_tr"])
        return u

    def _crossfit(self, spec, XS, yS):
        n = len(yS)
        c = self._step_cache(yS)
        u0, g0 = c["u0"], c["g0"]
        dlt, hte_all, blocks = np.zeros(n), np.zeros(n), []
        tree = spec.kind in ("SHAPE", "PAIR")
        for st, r in zip(self._fold_state, c["res"]):
            tr, te = st["tr"], st["te"]
            Xtr, Xte = (st["Xtr32"], st["Xte32"]) if tree else (st["Xtr"], st["Xte"])
            blk = make_block(spec, len(tr), XS.shape[1], self.random_state).fit(Xtr, r)
            p_tr = blk.predict(Xtr)
            H = float(np.quantile(np.abs(p_tr), self.h_quantile)) + 1e-12
            h_tr = np.clip(p_tr, -H, H)
            h_te = np.clip(blk.predict(Xte), -H, H)
            dlt[te] = h_te - st["W"] @ h_tr  # joint change when h moves into G
            hte_all[te] = h_te
            blocks.append((blk, H, h_tr, h_te))
        eta = self.loss_.line_search(yS, u0, dlt)
        if eta <= 0:
            return None
        D = c["L0"] - self.loss_.loss(yS, u0 + eta * dlt)
        # ranking score mixes joint gain with the gain of the slow system standing alone
        Dg = c["Lg0"] - self.loss_.loss(yS, g0 + eta * hte_all)
        Dm = (1 - self.beta) * D + self.beta * Dg
        mu, sd = float(Dm.mean()), float(Dm.std(ddof=1) + 1e-12)
        if float(D.mean()) <= self.gamma:  # must still improve the joint system out-of-fold
            return None
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, D=D, fold_blocks=blocks)

    def _advance_folds(self, XS, stat):
        for st, (blk, H, h_tr, h_te) in zip(self._fold_state, stat["fold_blocks"]):
            st["G_tr"] = st["G_tr"] + stat["eta"] * h_tr
            st["G_te"] = st["G_te"] + stat["eta"] * h_te
        self._cache = None

    def _oof_vector(self, n):
        return self._joint_oof(self._yS)

    def _oof_risk(self, yS):
        return float(np.mean(self.loss_.loss(yS, self._joint_oof(yS))))

    def _build_path(self, XS, yS, XV, kinds):
        self._init_folds(yS)
        G_S = np.full(len(yS), self.f0_)
        path, incV, incS, curve = [], [], [], [self._oof_risk(yS)]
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
            hV = np.clip(blk.predict(XV), -H, H)
            eta = best["eta"]
            G_S = G_S + eta * hS
            incS.append(eta * (hS - self._WSS @ hS))
            incV.append(eta * (hV - self._WVS @ hS))
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=eta, hS=hS,
                             snr_S=best["snr"], mu_S=best["mu"]))
            curve.append(self._oof_risk(yS))
            oof_traj.append(self._joint_oof(yS))
        T = int(np.argmin(curve))
        return dict(path=path[:T], incV=incV[:T], incS=incS[:T], curve=curve, T=T,
                    oof=np.vstack(oof_traj[: T + 1]))

    # ----------------------------------------------------------------------- fit
    def fit(self, X, y):
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac, random_state=self.random_state)
        self._XS, self._yS = XS, yS
        self.loss_ = HuberLoss.from_targets(yS)
        self.f0_ = self.loss_.init_score(yS)
        self._folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
        if self.naive_oof:
            self._folds = [(np.arange(len(yS)), np.arange(len(yS)))]
        self.memory_ = KernelMemory(XS, yS, seed=self.random_state, familiarity=self.familiarity)
        self._WSS = self.memory_.weights(XS)
        self._WVS = self.memory_.weights(XV)
        uV0 = self.f0_ + self._WVS @ (yS - self.f0_)  # memory-only reference system f0 (+) F
        self.steps_, self.certificate_, self.segments_ = [], [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        built = {k: self._build_path(XS, yS, XV, kinds) for k, kinds in self.families.items()}
        self.family_ = min(built, key=lambda k: min(built[k]["curve"]))
        self.oof_curves_ = {k: v["curve"] for k, v in built.items()}
        self._cert_data = (built[self.family_], yS, yV, uV0)
        self._certify_path(*self._cert_data)
        self.fit_time_ = time.time() - t0
        return self

    # ------------------------------------------------------------------- predict
    def _delta(self, s, Xq, Wq):
        h = np.clip(s["block"].predict(Xq), -s["H"], s["H"])
        return s["eta"] * (h - Wq @ s["hS"])

    def predict(self, X, refit=False, memory=True, path=None):
        """memory=False gives the 'lesioned' system: consolidated knowledge G only."""
        X = np.asarray(X, float)
        if refit:
            return self._predict_refit(X, memory)
        Wq = self.memory_.weights(X)
        steps = self.path_ if path is not None else self.steps_
        segs = [(0, len(steps), np.inf)] if path is not None else self.segments_
        u = np.full(len(X), self.f0_) + (Wq @ (self._yS - self.f0_) if memory else 0.0)
        G = np.full(len(X), self.f0_)
        for a, b, M in segs:
            if memory:
                seg = sum((self._delta(s, X, Wq) for s in steps[a:b]), np.zeros(len(X)))
                u = u + np.clip(seg, -M, M)
            for s in steps[a:b]:
                G = G + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
        return u if memory else G

    def refit(self, X, y):
        """Replay consolidated structure on S∪V and re-condition memory on all data (H14; not certified)."""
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
        self._rf_mem = KernelMemory(X, y - G, seed=self.random_state, familiarity=self.familiarity)
        self._rf_res = y - G
        return self

    def _predict_refit(self, X, memory=True):
        G = np.full(len(X), self._rf_f0)
        for blk, H, eta in self._rf_steps:
            G = G + eta * np.clip(blk.predict(X), -H, H)
        return G + (self._rf_mem.weights(X) @ self._rf_res if memory else 0.0)
