"""FrozenBaseCRB — certified residual boosting on top of a frozen base model F (V5.1 track E).

Standalone re-implementation of the ECL path/certification logic (ecl/core.py is read as reference only):
  * F is trained on H elsewhere and is never fitted here (hash checked before/after).
  * Proposal / path / eta / H / M use S only; the entire residual learner is cross-fitted
    (fold k's blocks are fitted on S minus I_k only and predict I_k).
  * Every fold and the full-S path start from F(X), not from a constant f0.
  * V labels enter only the e-process certification (Bonferroni over geometric checkpoints).
  * decision_function = F(X) + clip(sum of selected steps, -M, M) — the exact expression certified on V.
Imports only ecl.candidates / ecl.evalue / ecl.losses / ecl.core.geometric_checkpoints (all read-only).
"""
from __future__ import annotations

import numpy as np
from sklearn.model_selection import KFold

from ecl.candidates import Spec, base_library, make_block, pair_library  # noqa: F401
from ecl.core import geometric_checkpoints
from ecl.evalue import MixtureBettingEProcess, log_threshold
from ecl.losses import HuberLoss

from research_v5.common.core import hash_array, hash_model, normalize_gain


class FailClosed(RuntimeError):
    """Raised internally; the estimator then returns F unchanged with an explicit status."""


class UncertifiedModel:
    """Output of refit(): explicitly NOT certified and never used as the certified predictor (E0-14)."""
    certified = False

    def __init__(self, model):
        self.model = model

    def predict(self, X):
        return self.model.predict(X)


class FrozenBaseCRB:
    def __init__(self, alpha=0.05, gamma=0.0, n_folds=3, max_steps=32,
                 kinds=("CONST", "LIN", "SHAPE", "PAIR"), n_top_pair_features=6,
                 h_quantile=0.995, m_quantile=0.995, random_state=0, forced_path=None):
        if not (0 < alpha < 1) or gamma < 0:
            raise ValueError("invalid alpha/gamma")
        self.alpha, self.gamma, self.n_folds, self.max_steps = alpha, gamma, n_folds, max_steps
        self.kinds, self.n_top_pair_features = tuple(kinds), n_top_pair_features
        self.h_quantile, self.m_quantile, self.random_state = h_quantile, m_quantile, random_state
        self.forced_path = forced_path  # list of (Spec, eta): replay fixed choices (fold-leakage sentinel)

    # ------------------------------------------------------------------ public API
    def fit_frozen(self, base_model, X_S, y_S, X_V, y_V):
        self.base_model_ = base_model
        self.base_hash_ = hash_model(base_model)
        self.status_ = "ok"
        self.steps_, self.segments_, self.certificate_ = [], [], []
        self.selected_checkpoint_, self.selected_M_, self.certified_ = 0, None, False
        self.path_, self.incS_, self.incV_, self.curve_, self.T_ = [], [], [], [], 0
        self.checkpoints_, self.M_by_checkpoint_ = [], np.zeros(0)
        self.fold_audit_, self.fold_preds_ = [], []
        try:
            XS, XV = np.asarray(X_S, float), np.asarray(X_V, float)
            yS, yV = np.asarray(y_S, float), np.asarray(y_V, float)
            if XS.ndim != 2 or XV.ndim != 2 or len(XS) != len(yS) or len(XV) != len(yV):
                raise FailClosed("shape_mismatch")
            if len(yS) < 3 * self.n_folds or len(yV) < 1:
                raise FailClosed("too_few_rows")
            if not (np.all(np.isfinite(yS)) and np.all(np.isfinite(yV))):
                raise FailClosed("nonfinite_y")
            self._base_S = np.asarray(base_model.predict(XS), float).copy()
            self._base_V = np.asarray(base_model.predict(XV), float).copy()
            if not (np.all(np.isfinite(self._base_S)) and np.all(np.isfinite(self._base_V))):
                raise FailClosed("nonfinite_base_prediction")
            self.loss_ = HuberLoss.from_targets(yS)          # delta from y_S only
            if not np.isfinite(self.loss_.delta):
                raise FailClosed("nonfinite_huber_delta")
            self._folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
            self._build_path(XS, yS, XV)
            self._certify(yV)
        except FailClosed as e:
            self._fail_closed(str(e))
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as e:
            self._fail_closed(f"exception:{type(e).__name__}:{str(e)[:120]}")
        if hash_model(base_model) != self.base_hash_:      # spec §9: base mutation -> STOP
            raise RuntimeError("frozen base model was mutated")
        return self

    def decision_function(self, X):
        X = np.asarray(X, float)
        u = np.asarray(self.base_model_.predict(X), float).copy()
        for a, b, M in self.segments_:
            seg = np.zeros(len(X), dtype=float)
            for st in self.path_[a:b]:
                seg = seg + self._step(st["block"], st["H"], st["eta"], X)
            u = u + np.clip(seg, -M, M)
        return u

    def predict(self, X):
        return self.decision_function(X)

    def decision_function_uncert(self, X):
        """Lesion arm CRB_uncert: the whole S-selected path, no V certification and no M clip."""
        X = np.asarray(X, float)
        u = np.asarray(self.base_model_.predict(X), float).copy()
        seg = np.zeros(len(X), dtype=float)
        for st in self.path_:
            seg = seg + self._step(st["block"], st["H"], st["eta"], X)
        return u + seg

    def refit(self, X, y, model_factory):
        """Refitting on S+V is allowed only as an explicitly uncertified model (E0-14)."""
        m = model_factory()
        m.fit(np.asarray(X, float), np.asarray(y, float))
        return UncertifiedModel(m)

    def path_signature(self):
        return dict(specs=[st["spec"].name() for st in self.path_],
                    eta=[float(st["eta"]) for st in self.path_], H=[float(st["H"]) for st in self.path_],
                    T=int(self.T_), checkpoints=list(self.checkpoints_),
                    M=[float(m) for m in self.M_by_checkpoint_],
                    incS=[hash_array(a) for a in self.incS_], incV=[hash_array(a) for a in self.incV_],
                    delta=float(self.loss_.delta) if hasattr(self, "loss_") else None)

    # ------------------------------------------------------------------ internals
    def _fail_closed(self, reason):
        self.status_ = "fail_closed:" + reason
        self.steps_, self.segments_, self.selected_checkpoint_, self.certified_ = [], [], 0, False

    @staticmethod
    def _step(blk, H, eta, X):
        return eta * np.clip(blk.predict(X), -H, H)

    def _crossfit(self, spec, XS, yS, eta_fixed=None):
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
        eta = self.loss_.line_search(yS, u_oof, oof) if eta_fixed is None else float(eta_fixed)
        if eta <= 0:
            return None
        D = self.loss_.loss(yS, u_oof) - self.loss_.loss(yS, u_oof + eta * oof)
        mu, sd = float(D.mean()), float(D.std(ddof=1) + 1e-12)
        return dict(spec=spec, eta=eta, mu=mu, sd=sd, snr=mu / sd, fold_blocks=blocks, oof=oof)

    def _propose(self, XS, yS):
        d = XS.shape[1]
        stats = [s for s in (self._crossfit(sp, XS, yS) for sp in base_library(d, self.kinds)) if s is not None]
        if "PAIR" in self.kinds:
            shapes = sorted([s for s in stats if s["spec"].kind == "SHAPE"], key=lambda s: -s["snr"])
            top = [s["spec"].features[0] for s in shapes[: self.n_top_pair_features]]
            if len(top) >= 2:
                stats += [s for s in (self._crossfit(sp, XS, yS) for sp in pair_library(top)) if s is not None]
        stats = [s for s in stats if s["mu"] > self.gamma]
        return sorted(stats, key=lambda s: -s["snr"])

    def _oof_risk(self, yS):
        tot = 0.0
        for st in self._fold_state:
            tot += float(np.sum(self.loss_.loss(yS[st["te"]], st["u_te"])))
        return tot / len(yS)

    def _build_path(self, XS, yS, XV):
        self._fold_state = [dict(tr=tr, te=te, u_tr=self._base_S[tr].copy(), u_te=self._base_S[te].copy())
                            for tr, te in self._folds]
        for st in self._fold_state:                       # E0-05: held-out rows never in the fitting set
            if np.intersect1d(st["tr"], st["te"]).size:
                raise RuntimeError("fold overlap")
        uS = self._base_S.copy()
        path, incS, incV, curve = [], [], [], [self._oof_risk(yS)]
        n_iter = self.max_steps if self.forced_path is None else len(self.forced_path)
        for t in range(n_iter):
            if self.forced_path is None:
                ranked = self._propose(XS, yS)
                if not ranked:
                    break
                best = ranked[0]
            else:
                sp, eta = self.forced_path[t]
                best = self._crossfit(sp, XS, yS, eta_fixed=eta)
                if best is None:
                    break
            self.fold_preds_.append([best["oof"][st["te"]].copy() for st in self._fold_state])
            self.fold_audit_.append([dict(tr_hash=hash_array(st["tr"]), te_hash=hash_array(st["te"]),
                                          n_tr=len(st["tr"]), n_te=len(st["te"])) for st in self._fold_state])
            for st, (blk, H) in zip(self._fold_state, best["fold_blocks"]):
                st["u_tr"] = st["u_tr"] + self._step(blk, H, best["eta"], XS[st["tr"]])
                st["u_te"] = st["u_te"] + self._step(blk, H, best["eta"], XS[st["te"]])
            r = self.loss_.neg_gradient(yS, uS)
            blk = make_block(best["spec"], len(yS), XS.shape[1], self.random_state).fit(XS, r)
            H = float(np.quantile(np.abs(blk.predict(XS)), self.h_quantile)) + 1e-12
            sS, sV = self._step(blk, H, best["eta"], XS), self._step(blk, H, best["eta"], XV)
            if not (np.all(np.isfinite(sS)) and np.all(np.isfinite(sV)) and np.isfinite(H)):
                raise FailClosed("nonfinite_step")
            uS = uS + sS
            incS.append(sS)
            incV.append(sV)
            path.append(dict(spec=best["spec"], block=blk, H=H, eta=float(best["eta"]),
                             snr_S=best["snr"], mu_S=best["mu"]))
            curve.append(self._oof_risk(yS))
        T = int(np.argmin(curve))                          # S-only stopping at the OOF minimum
        self.curve_, self.T_ = curve, T
        self.path_, self.incS_, self.incV_ = path[:T], incS[:T], incV[:T]
        self.full_path_len_ = len(path)

    def _certify(self, yV):
        T = self.T_
        cps = geometric_checkpoints(T) if T > 0 else []
        self.checkpoints_ = cps
        level = self.alpha / max(len(cps), 1)
        thr = log_threshold(level)
        # cumulative corrections by sequential addition (identical op order to decision_function)
        cumS, cumV = [], []
        cs, cv = np.zeros(len(self._base_S)), np.zeros(len(yV))
        for a, b in zip(self.incS_, self.incV_):
            cs = cs + a
            cv = cv + b
            cumS.append(cs)
            cumV.append(cv)
        uV = self._base_V
        best_c, best_loss, best_M = 0, np.inf, None
        Ms = []
        for c in cps:
            M = float(np.quantile(np.abs(cumS[c - 1]), self.m_quantile)) + 1e-12
            Ms.append(M)
            u_new = uV + np.clip(cumV[c - 1], -M, M)
            D = self.loss_.loss(yV, uV) - self.loss_.loss(yV, u_new)
            B = self.loss_.diff_bound(M)
            z = normalize_gain(D, self.gamma, B)
            ok, n_used, lw = MixtureBettingEProcess().run(z, thr)
            vloss = float(np.mean(self.loss_.loss(yV, u_new)))
            self.certificate_.append(dict(checkpoint=c, certified=bool(ok), n_used=int(n_used), log_e=float(lw),
                                          log_threshold=thr, level=level, B=B, M=M, V_loss=vloss,
                                          mean_D_V=float(np.mean(D)), min_Z=float(np.min(z))))
            if ok and vloss < best_loss:
                best_c, best_loss, best_M = c, vloss, M
        self.M_by_checkpoint_ = np.asarray(Ms, float)
        if best_c > 0:
            self.segments_ = [(0, best_c, best_M)]
            self.steps_ = self.path_[:best_c]
            self.selected_checkpoint_, self.selected_M_, self.certified_ = best_c, best_M, True
            self._cert_pred_V_ = uV + np.clip(cumV[best_c - 1], -best_M, best_M)
        else:
            self._cert_pred_V_ = uV.copy()
