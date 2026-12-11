"""TFM memory for EGC (J2.0): F(x; X_ctx, r) = TFM(x | {(x_j, r_j)}) — a tabular foundation model used in-context
with the residuals as labels (ALGORITHM_SPECIFICATION §15.2). Non-linear in r, so EGC uses the general change
    Delta(x) = eta h(x) + F(x; r - eta h_ctx) - F(x; r)          ("two in-context calls", §15.3).

Interface (§19, "giao diện bộ nhớ"): __init__(X_ctx, ..., seed) reads only the context; predict_residual(Xq, R)
with R of shape (n_ctx, m) returns (n_q, m): column j = F(Xq; X_ctx, R[:, j]).
GPU efficiency (T2): all m label columns share X_ctx and Xq, so every label column (x every ensemble member)
goes through ONE batched forward; the X-side preprocessing is fitted once per context. Equivalence with the
stock estimator (fit(X_ctx, r).predict(Xq)) is a test (tests/test_memory_tfm.py, tolerance 1e-5 on CPU).

Backends
  tabicl   TabICL v2 regressor (BSD-3; checkpoint tabicl-regressor-v2-20260212.ckpt)
  tabpfn   TabPFN regressor via TabPFNRegressor.predict_batched (version / checkpoint from model_path; TabPFN-2.5
           weights need the owner's licence acceptance, see state/DECISIONS.md)
Weights are looked up offline: $ECG_ASSETS/weights/<file> (Kaggle RTX has no internet, QR-A03).
"""
from __future__ import annotations

import os

import numpy as np

TABICL_CKPT = "tabicl-regressor-v2-20260212.ckpt"


def _weights(name):
    for root in (os.environ.get("ECG_ASSETS"), os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")):
        for cand in ((os.path.join(root, "weights", name), os.path.join(root, name)) if root else ()):
            if os.path.exists(cand):            # <root>/weights/<f> or flat dataset layout <root>/<f>
                return cand
    return None


def _zscore_cols(R):
    """StandardScaler semantics per column (ddof=0, zero scale -> 1), as the stock estimators do."""
    mu = R.mean(0)
    sd = R.std(0)
    sd = np.where(sd == 0, 1.0, sd)
    return (R - mu) / sd, mu, sd


class TFMMemory:
    linear = False

    def __init__(self, Xc, backend="tabicl", seed=0, n_estimators=8, device=None, batch_size=None,
                 model_path=None, **kw):
        self.Xc = np.asarray(Xc, float)
        self.backend = backend
        self.seed = seed
        self.n_estimators = n_estimators
        self.device = device
        self.batch_size = batch_size
        self.model_path = model_path
        self.kw = kw
        self._est = None
        self.calls = 0           # label columns predicted (cost accounting, J2.0 metric)
        self.forwards = 0

    # ------------------------------------------------------------------ tabicl
    def _tabicl(self):
        if self._est is None:
            from tabicl import TabICLRegressor
            path = self.model_path or _weights(TABICL_CKPT)
            est = TabICLRegressor(n_estimators=self.n_estimators, random_state=self.seed, device=self.device,
                                  model_path=path, allow_auto_download=path is None,
                                  batch_size=self.batch_size or 8, **self.kw)
            # the X-side state (encoder, ensemble views) does not depend on y for regression: fit once
            est.fit(self.Xc, np.zeros(len(self.Xc)) + np.arange(len(self.Xc)) % 2)
            self._est = est
        return self._est

    def _predict_tabicl(self, Xq, R):
        est = self._tabicl()
        Rz, mu, sd = _zscore_cols(R)
        m = R.shape[1]
        Xe = est.X_encoder_.transform(np.asarray(Xq, float))
        data = est.ensemble_generator_.transform(Xe, mode="both")
        outs, n_members = [], 0
        for Xs, ys in data.values():                 # one entry per normalisation method
            E = Xs.shape[0]
            n_members += E
            Xb = np.broadcast_to(Xs[None], (m,) + Xs.shape).reshape((m * E,) + Xs.shape[1:])
            yb = np.broadcast_to(Rz.T[:, None, :], (m, E, Rz.shape[0])).reshape(m * E, Rz.shape[0])
            o = est._batch_forward(np.ascontiguousarray(Xb), np.ascontiguousarray(yb, dtype=np.float32))
            outs.append(o.reshape(m, E, -1).sum(1))  # (m, n_q): sum over this method's members
            self.forwards += 1
        z = np.sum(outs, 0) / n_members              # mean over all ensemble members (as est.predict)
        return (z * sd[:, None] + mu[:, None]).T

    # ------------------------------------------------------------------ tabpfn
    def _tabpfn(self):
        if self._est is None:
            from tabpfn import TabPFNRegressor
            kw = dict(n_estimators=self.n_estimators, random_state=self.seed, **self.kw)
            if self.device:
                kw["device"] = self.device
            if self.model_path:
                kw["model_path"] = self.model_path
            self._est = TabPFNRegressor(**kw)
        return self._est

    def _predict_tabpfn(self, Xq, R):
        est = self._tabpfn()
        m = R.shape[1]
        Xq = np.asarray(Xq, float)
        res = est.predict_batched([self.Xc] * m, [R[:, j] for j in range(m)], [Xq] * m, output_type="mean")
        self.forwards += 1
        return np.column_stack([np.asarray(r, float) for r in res])

    # ------------------------------------------------------------------ public
    def predict_residual(self, Xq, R):
        R = np.asarray(R, float)
        if R.ndim == 1:
            R = R[:, None]
        self.calls += R.shape[1]
        if len(Xq) == 0:
            return np.zeros((0, R.shape[1]))
        f = self._predict_tabicl if self.backend == "tabicl" else self._predict_tabpfn
        return f(Xq, R)

    def stock_predict(self, Xq, r):
        """Reference: the unmodified estimator fitted on (X_ctx, r) (J2.0 equivalence, 'TFM gốc')."""
        if self.backend == "tabicl":
            from tabicl import TabICLRegressor
            path = self.model_path or _weights(TABICL_CKPT)
            est = TabICLRegressor(n_estimators=self.n_estimators, random_state=self.seed, device=self.device,
                                  model_path=path, allow_auto_download=path is None,
                                  batch_size=self.batch_size or 8, **self.kw)
        else:
            from tabpfn import TabPFNRegressor
            kw = dict(n_estimators=self.n_estimators, random_state=self.seed, **self.kw)
            if self.device:
                kw["device"] = self.device
            if self.model_path:
                kw["model_path"] = self.model_path
            est = TabPFNRegressor(**kw)
        return np.asarray(est.fit(self.Xc, np.asarray(r, float)).predict(np.asarray(Xq, float)), float)
