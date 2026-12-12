"""EGC for binary classification (spec §15.8, job J2.6, hypothesis H18).

Joint system on the logit scale:  u(x) = G(x) + W(x) w(y_ctx, G(X_ctx)) with the bounded
local-Newton working residual
    w(y, G) = clip((y - p(G)) / max(p(G)(1 - p(G)), 0.05), -4, 4),   p = clipped sigmoid.
Memory = kernel ridge on w (same KernelMemory as regression, lambda chosen by LOO on w(y, f0)).
Consolidating eta*h changes the joint prediction by
    Delta(x) = eta*h(x) + W(x) [w(y, G + eta*h) - w(y, G)]
(non-linear in eta, so eta is a golden-section search on [0, 2]). The memory terms telescope:
    sum_t Delta_t(x) = sum_t eta_t h_t(x) + W(x)[w(y, G_T) - w(y, f0)],
so the certified joint system at step c is exactly G_c + W w(y_S, G_c(X_S)).
Certification is unchanged: clipped log-loss is 1-Lipschitz in the logit, so B = M + gamma.
Invariants: every quantity is built from S; y_V is read only by the e-process (I1, I2).
"""
from __future__ import annotations

import time

import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split

from .candidates import make_block
from .egc import EGC, KernelMemory
from .losses import ClippedLogLoss, _golden

W_FLOOR, W_CLIP = 0.05, 4.0


class EGCClassifier(EGC):
    """Binary EGC (labels in {0, 1})."""

    def __init__(self, eta_max=2.0, block_target="gradient", **kw):
        self.eta_max = eta_max
        # "newton": blocks fit the bounded working residual w (LogitBoost-style local Newton step,
        # same scaling as the memory); "gradient": blocks fit y - p (ECL v1 log-loss default).
        self.block_target = block_target
        super().__init__(**kw)
        self.task = "classification"
        self.loss_name = "logloss"

    def _target(self, y, G):
        return self._w(y, G) if self.block_target == "newton" else self.loss_.neg_gradient(y, G)

    # ------------------------------------------------------------ working residual
    def _w(self, y, G):
        p = self.loss_.prob(G)
        return np.clip((y - p) / np.maximum(p * (1 - p), W_FLOOR), -W_CLIP, W_CLIP)

    # ------------------------------------------------------------- proposal (joint)
    def _init_folds(self, yS):
        XS = self._XS
        XS32 = XS.astype(np.float32)
        self._fold_state = []
        for tr, te in self._folds:
            mem = KernelMemory(XS[tr], self._w(yS[tr], np.full(len(tr), self.f0_)),
                               seed=self.random_state, familiarity=self.familiarity)
            self._fold_state.append(dict(tr=tr, te=te, W=mem.weights(XS[te]),
                                         Xtr=XS[tr], Xte=XS[te], Xtr32=XS32[tr], Xte32=XS32[te],
                                         G_tr=np.full(len(tr), self.f0_),
                                         G_te=np.full(len(te), self.f0_)))
        self._cache = None

    def _step_cache(self, yS):
        if self._cache is None:
            u0, g0 = np.zeros(len(yS)), np.zeros(len(yS))
            res, wr = [], []
            for st in self._fold_state:
                tr, te = st["tr"], st["te"]
                w0 = self._w(yS[tr], st["G_tr"])
                res.append(w0 if self.block_target == "newton" else self.loss_.neg_gradient(yS[tr], st["G_tr"]))
                wr.append(w0)
                u0[te] = st["G_te"] + st["W"] @ w0
                g0[te] = st["G_te"]
            self._cache = dict(res=res, wr=wr, u0=u0, g0=g0,
                               L0=self.loss_.loss(yS, u0), Lg0=self.loss_.loss(yS, g0))
        return self._cache

    def _joint_oof(self, yS):
        u = np.zeros(len(yS))
        for st in self._fold_state:
            u[st["te"]] = st["G_te"] + st["W"] @ self._w(yS[st["tr"]], st["G_tr"])
        return u

    def _crossfit(self, spec, XS, yS):
        n = len(yS)
        c = self._step_cache(yS)
        u0, g0 = c["u0"], c["g0"]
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

        def joint(eta):  # OOF joint prediction after moving eta*h into G
            u = u0.copy()
            for st, w0, (_, _, h_tr, h_te) in zip(self._fold_state, c["wr"], blocks):
                te = st["te"]
                u[te] += eta * h_te + st["W"] @ (self._w(yS[st["tr"]], st["G_tr"] + eta * h_tr) - w0)
            return u

        eta = _golden(lambda e: float(np.mean(self.loss_.loss(yS, joint(e)))), 0.0, self.eta_max)
        if eta <= 0:
            return None
        D = c["L0"] - self.loss_.loss(yS, joint(eta))
        Dg = c["Lg0"] - self.loss_.loss(yS, g0 + eta * hte_all)
        Dm = (1 - self.beta) * D + self.beta * Dg
        mu, sd = float(Dm.mean()), float(Dm.std(ddof=1) + 1e-12)
        if float(D.mean()) <= self.gamma:
            return None
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, D=D, fold_blocks=blocks)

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
            r = self._target(yS, G_S)
            blk = make_block(best["spec"], len(yS), XS.shape[1], self.random_state).fit(XS, r)
            pS = blk.predict(XS)
            H = float(np.quantile(np.abs(pS), self.h_quantile)) + 1e-12
            hS = np.clip(pS, -H, H)
            hV = np.clip(blk.predict(XV), -H, H)
            eta = best["eta"]
            G_new = G_S + eta * hS
            dS = self._w(yS, G_new) - self._w(yS, G_S)  # memory-side change (telescopes over t)
            G_S = G_new
            incS.append(eta * hS + self._WSS @ dS)
            incV.append(eta * hV + self._WVS @ dS)
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=eta, dS=dS,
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
        if not np.all(np.isin(y, (0.0, 1.0))):
            raise ValueError("EGCClassifier expects binary labels in {0, 1}")
        try:  # G0-A-05: too-rare minority class -> explicit input-contract error (valid inputs unchanged)
            XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac,
                                              random_state=self.random_state, stratify=y)
            folds = list(StratifiedKFold(self.n_folds, shuffle=True,
                                         random_state=self.random_state).split(XS, yS))
        except ValueError as e:
            counts = {int(k): int(v) for k, v in zip(*np.unique(y, return_counts=True))}
            raise ValueError(f"EGCClassifier: class counts {counts} too small for the stratified S/V split "
                             f"(val_frac={self.val_frac}) and {self.n_folds}-fold proposal cross-fitting; "
                             f"need every class in every fold ({e})") from e
        self._XS, self._yS = XS, yS
        self.loss_ = ClippedLogLoss()
        self.f0_ = self.loss_.init_score(yS)
        self._folds = folds
        if self.naive_oof:
            self._folds = [(np.arange(len(yS)), np.arange(len(yS)))]
        self._w0 = self._w(yS, np.full(len(yS), self.f0_))
        self.memory_ = KernelMemory(XS, self._w0, seed=self.random_state, familiarity=self.familiarity)
        self._WSS = self.memory_.weights(XS)
        self._WVS = self.memory_.weights(XV)
        uV0 = self.f0_ + self._WVS @ self._w0  # memory-only reference system f0 (+) F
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
        return s["eta"] * h + Wq @ s["dS"]

    def decision_function(self, X, refit=False, memory=True, path=None):
        """Joint logit; memory=False gives the lesioned slow system G alone."""
        X = np.asarray(X, float)
        if refit:
            return self._predict_refit(X, memory)
        Wq = self.memory_.weights(X) if memory else None
        steps = self.path_ if path is not None else self.steps_
        segs = [(0, len(steps), np.inf)] if path is not None else self.segments_
        u = np.full(len(X), self.f0_) + (Wq @ self._w0 if memory else 0.0)
        G = np.full(len(X), self.f0_)
        for a, b, M in segs:
            if memory:
                seg = sum((self._delta(s, X, Wq) for s in steps[a:b]), np.zeros(len(X)))
                u = u + np.clip(seg, -M, M)
            for s in steps[a:b]:
                G = G + s["eta"] * np.clip(s["block"].predict(X), -s["H"], s["H"])
        return u if memory else G

    def predict_proba(self, X, refit=False, memory=True, path=None):
        p = self.loss_.output(self.decision_function(X, refit=refit, memory=memory, path=path))
        return np.column_stack([1 - p, p])

    def predict(self, X, refit=False, memory=True, path=None):
        return (self.predict_proba(X, refit, memory, path)[:, 1] >= 0.5).astype(float)

    def refit(self, X, y):
        """Replay consolidated structure on S∪V, re-condition memory on w(y, G) (not certified)."""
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
        self._rf_mem = KernelMemory(X, self._rf_res, seed=self.random_state, familiarity=self.familiarity)
        return self


def memory_only_classifier(Xtr, ytr, Xte, seed=0, familiarity=False):
    """Memory-only baseline on the same logit scale: f0 + W w(y, f0)."""
    loss = ClippedLogLoss()
    ytr = np.asarray(ytr, float)
    f0 = loss.init_score(ytr)
    p = loss.prob(np.full(len(ytr), f0))
    w0 = np.clip((ytr - p) / np.maximum(p * (1 - p), W_FLOOR), -W_CLIP, W_CLIP)
    mem = KernelMemory(np.asarray(Xtr, float), w0, seed=seed, familiarity=familiarity)
    return loss.output(f0 + mem.weights(np.asarray(Xte, float)) @ w0)
