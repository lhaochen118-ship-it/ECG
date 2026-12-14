"""Baseline model zoo for research_v1 (G0-C; reused by Wave-1 screens). Fixed, documented configurations — no
tuning on test data. Every model: fit(X_df, y) on train rows only; predict(X_df) (regression) or
predict_proba(X_df) -> (n, n_classes).

Configurations (registered 2026-12-12, G0-C):
  catboost   CatBoost defaults (1000 trees, auto lr), native categoricals, early stopping (100 rounds) on a 10 %
             train-internal holdout, then the selected iteration count is kept
  lightgbm   lr 0.05, up to 2000 trees, num_leaves 31, native categoricals, early stopping as above
  xgboost    lr 0.05, up to 2000 trees, hist, enable_categorical, early stopping as above
  realmlp    pytabkit RealMLP_TD (tuned defaults of Holzmüller et al. 2024)
  tabicl     TabICL v2 (BSD-3), checkpoints tabicl-{classifier,regressor}-v2-20260212.ckpt, n_estimators 8
  tabpfn35   TabPFN-3.5 (tabpfn-v3.5-20260909), non-commercial research/evaluation use only (licence in
             research_v1/jobs/G0-C/licenses); outputs never used to train/distil other models
  egc        current EGC v2.0 (ecl.egc.EGC / EGCClassifier, defaults), certified predictor; binary/regression only
  egc_refit  same fit, refit predictor (S∪V; not covered by the certificate, RC-12)
  memory     current KernelMemory-only predictor (isotropic RBF memory, the EGC reference system)
Numeric-matrix models (egc*, memory) use train-only preprocessing: numeric median impute + missing indicators,
categoricals one-hot on the 20 most frequent train levels (+ 'other'), then standardisation.
"""
from __future__ import annotations

import os
import warnings

import numpy as np
import pandas as pd

THREADS = int(os.environ.get("RV1_THREADS", os.cpu_count() or 1))
DEVICE = os.environ.get("RV1_DEVICE", "cpu")


def _holdout(y, task, seed, frac=0.1):
    rng = np.random.default_rng(seed + 77)
    n = len(y)
    idx = rng.permutation(n)
    k = max(1, int(frac * n))
    return idx[k:], idx[:k]


class NumericPrep:
    """Train-only preprocessing to a float matrix."""

    def __init__(self, top=20):
        self.top = top

    def fit(self, X):
        self.num = [c for c in X.columns if str(X[c].dtype) != "category"]
        self.cat = [c for c in X.columns if str(X[c].dtype) == "category"]
        self.med = {c: float(np.nanmedian(X[c].to_numpy(float))) if X[c].notna().any() else 0.0 for c in self.num}
        self.nan_cols = [c for c in self.num if X[c].isna().any()]
        self.levels = {c: list(X[c].astype(str).value_counts().index[:self.top]) for c in self.cat}
        M = self._raw(X)
        self.mu, self.sd = M.mean(0), M.std(0)
        self.sd[self.sd == 0] = 1.0
        return self

    def _raw(self, X):
        cols = [X[c].to_numpy(float) for c in self.num]
        cols = [np.where(np.isnan(v), self.med[c], v) for v, c in zip(cols, self.num)]
        cols += [X[c].isna().to_numpy(float) for c in self.nan_cols]
        for c in self.cat:
            s = X[c].astype(str).to_numpy()
            for lv in self.levels[c]:
                cols.append((s == lv).astype(float))
            cols.append((~np.isin(s, self.levels[c])).astype(float))
        return np.column_stack(cols) if cols else np.zeros((len(X), 1))

    def transform(self, X):
        return (self._raw(X) - self.mu) / self.sd


class Model:
    name = "base"

    def __init__(self, task, seed=0, n_classes=2):
        self.task, self.seed, self.n_classes = task, seed, n_classes
        self.info = {}

    @property
    def clf(self):
        return self.task != "regression"


class CatBoostM(Model):
    name = "catboost"

    def fit(self, X, y):
        from catboost import CatBoostClassifier, CatBoostRegressor
        cats = [c for c in X.columns if str(X[c].dtype) == "category"]
        self.cats = cats
        Xc = self._X(X)
        tr, va = _holdout(y, self.task, self.seed)
        kw = dict(random_seed=self.seed, thread_count=THREADS, verbose=False, cat_features=cats,
                  od_type="Iter", od_wait=100, allow_writing_files=False)
        if self.clf:
            kw["loss_function"] = "Logloss" if self.n_classes == 2 else "MultiClass"
        M = (CatBoostClassifier if self.clf else CatBoostRegressor)(**kw)
        M.fit(Xc.iloc[tr], y[tr], eval_set=(Xc.iloc[va], y[va]), use_best_model=True)
        self.m = M
        self.info["iterations"] = int(M.get_best_iteration() or 0) + 1
        return self

    def _X(self, X):
        Xc = X.copy()
        for c in self.cats:   # missing category -> its own level (pandas 3 keeps NA through astype(str))
            Xc[c] = Xc[c].astype(object).where(Xc[c].notna(), "__nan__").astype(str)
        return Xc

    def predict(self, X):
        return self.m.predict(self._X(X))

    def predict_proba(self, X):
        return self.m.predict_proba(self._X(X))


class LightGBMM(Model):
    name = "lightgbm"

    def fit(self, X, y):
        import lightgbm as lgb
        tr, va = _holdout(y, self.task, self.seed)
        kw = dict(n_estimators=2000, learning_rate=0.05, num_leaves=31, random_state=self.seed, n_jobs=THREADS,
                  verbose=-1)
        M = (lgb.LGBMClassifier if self.clf else lgb.LGBMRegressor)(**kw)
        M.fit(X.iloc[tr], y[tr], eval_set=[(X.iloc[va], y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
        self.m = M
        self.info["iterations"] = int(M.best_iteration_ or 0)
        return self

    def predict(self, X):
        return self.m.predict(X)

    def predict_proba(self, X):
        return self.m.predict_proba(X)


class XGBoostM(Model):
    name = "xgboost"

    def fit(self, X, y):
        import xgboost as xgb
        tr, va = _holdout(y, self.task, self.seed)
        kw = dict(n_estimators=2000, learning_rate=0.05, tree_method="hist", enable_categorical=True,
                  random_state=self.seed, n_jobs=THREADS, early_stopping_rounds=100, max_cat_to_onehot=1)
        M = (xgb.XGBClassifier if self.clf else xgb.XGBRegressor)(**kw)
        M.fit(X.iloc[tr], y[tr], eval_set=[(X.iloc[va], y[va])], verbose=False)
        self.m = M
        self.info["iterations"] = int(M.best_iteration or 0) + 1
        return self

    def predict(self, X):
        return self.m.predict(X)

    def predict_proba(self, X):
        return self.m.predict_proba(X)


class RealMLPM(Model):
    name = "realmlp"

    def fit(self, X, y):
        from pytabkit import RealMLP_TD_Classifier, RealMLP_TD_Regressor
        cls = RealMLP_TD_Classifier if self.clf else RealMLP_TD_Regressor
        # pytabkit rejects NaN in numeric columns: train-only median impute + missing indicators (runbook §3.1)
        num = [c for c in X.columns if str(X[c].dtype) != "category"]
        self.med = {c: (float(X[c].median()) if X[c].notna().any() else 0.0) for c in num}
        self.nan_cols = [c for c in num if X[c].isna().any()]
        self.m = cls(random_state=self.seed, n_threads=THREADS, device=DEVICE, verbosity=0)
        self.m.fit(self._X(X), y)
        return self

    def _X(self, X):
        Xc = X.copy()
        for c in self.nan_cols:
            Xc[c + "__nan"] = X[c].isna().astype(float)
        for c, v in self.med.items():
            Xc[c] = Xc[c].fillna(v)
        return Xc

    def predict(self, X):
        return np.asarray(self.m.predict(self._X(X)), float)

    def predict_proba(self, X):
        return self.m.predict_proba(self._X(X))


def _weights_path(name):
    for root in (os.environ.get("ECG_ASSETS"), os.environ.get("RV1_WEIGHTS")):
        if root:
            for cand in (os.path.join(root, name), os.path.join(root, "weights", name)):
                if os.path.exists(cand):
                    return cand
    return None


class TabICLM(Model):
    name = "tabicl"

    def fit(self, X, y):
        from tabicl import TabICLClassifier, TabICLRegressor
        ck = "tabicl-classifier-v2-20260212.ckpt" if self.clf else "tabicl-regressor-v2-20260212.ckpt"
        path = _weights_path(ck)
        kw = dict(n_estimators=8, random_state=self.seed, device=DEVICE, checkpoint_version=ck)
        if path:
            kw.update(model_path=path, allow_auto_download=False)
        self.m = (TabICLClassifier if self.clf else TabICLRegressor)(**kw)
        self.m.fit(X, y)
        self.info["checkpoint"] = ck
        return self

    def predict(self, X):
        return np.asarray(self.m.predict(X), float)

    def predict_proba(self, X):
        return self.m.predict_proba(X)


class TabPFN35M(Model):
    name = "tabpfn35"
    CKPT = "tabpfn-v3.5-20260909.safetensors"

    def fit(self, X, y):
        from tabpfn import TabPFNClassifier, TabPFNRegressor
        kw = dict(random_state=self.seed, device=DEVICE)
        ck = self.CKPT.replace(".safetensors", "_multiclass.safetensors") if self.task == "multiclass" else self.CKPT
        path = _weights_path(ck)
        if path:
            kw["model_path"] = path
        self.m = (TabPFNClassifier if self.clf else TabPFNRegressor)(**kw)
        self.m.fit(X, y)
        self.info["checkpoint"] = ck
        return self

    def predict(self, X):
        return np.asarray(self.m.predict(X), float)

    def predict_proba(self, X):
        return self.m.predict_proba(X)


class NotApplicable(Exception):
    """Model outside its registered envelope for this task (recorded as NOT_RUN with the reason)."""


EGC_TRAIN_CAP = 2000   # historical protocol (J2.1/J3.4: n = min(2000, pool)); measured ~2,000 s/fit at n~3,000
EGC_MAX_D = 300        # prepared features; EGC was only ever run with d <= 200 (TabArena eligibility)


def _egc_rows(n, seed):
    if n <= EGC_TRAIN_CAP:
        return np.arange(n)
    return np.sort(np.random.default_rng(seed + 5000).choice(n, EGC_TRAIN_CAP, replace=False))


class _EGCBase(Model):
    refit = False

    def fit(self, X, y):
        from ecl.egc import EGC
        from ecl.egc_clf import EGCClassifier
        if self.task == "multiclass":
            raise NotApplicable("EGC is binary/regression only")
        rows = _egc_rows(len(y), self.seed)
        X, y = X.iloc[rows], y[rows]
        self.prep = NumericPrep().fit(X)
        Z = self.prep.transform(X)
        if Z.shape[1] > EGC_MAX_D:
            raise NotApplicable(f"{Z.shape[1]} prepared features > EGC_MAX_D={EGC_MAX_D}")
        self.m = (EGCClassifier if self.clf else EGC)(random_state=self.seed)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.m.fit(Z, y.astype(float))
            self.m.refit(Z, y.astype(float))       # refit predictor from the same fit (not certified, RC-12)
        self.info.update(certified_segments=len(self.m.segments_), path_len=len(self.m.path_),
                         n_train_used=len(rows), d_prepared=int(Z.shape[1]))
        return self

    def predict(self, X, refit=None):
        return self.m.predict(self.prep.transform(X), refit=self.refit if refit is None else refit)

    def predict_proba(self, X, refit=None):
        return self.m.predict_proba(self.prep.transform(X), refit=self.refit if refit is None else refit)


class EGCM(_EGCBase):
    name = "egc"


class EGCRefitM(_EGCBase):
    name = "egc_refit"
    refit = True


class MemoryM(Model):
    name = "memory"

    def fit(self, X, y):
        from ecl.egc import KernelMemory
        if self.task == "multiclass":
            raise NotApplicable("memory baseline is binary/regression only")
        rows = _egc_rows(len(y), self.seed)
        X, y = X.iloc[rows], y[rows]
        self.prep = NumericPrep().fit(X)
        Z = self.prep.transform(X)
        if Z.shape[1] > EGC_MAX_D:
            raise NotApplicable(f"{Z.shape[1]} prepared features > EGC_MAX_D={EGC_MAX_D}")
        self.info.update(n_train_used=len(rows), d_prepared=int(Z.shape[1]))
        self.f0 = float(np.mean(y))
        self.mem = KernelMemory(Z, y.astype(float), seed=self.seed, familiarity=False)
        self.Z, self.y = Z, y.astype(float)
        return self

    def _raw(self, X):
        W = self.mem.weights(self.prep.transform(X))
        return self.f0 + W @ (self.y - self.f0)

    def predict(self, X):
        return self._raw(X)

    def predict_proba(self, X):
        p = np.clip(self._raw(X), 1e-3, 1 - 1e-3)
        return np.column_stack([1 - p, p])


ZOO = {c.name: c for c in (CatBoostM, LightGBMM, XGBoostM, RealMLPM, TabICLM, TabPFN35M, EGCM, EGCRefitM, MemoryM)}
GPU_MODELS = {"tabicl", "tabpfn35", "realmlp"}
LICENSES = dict(catboost="Apache-2.0", lightgbm="MIT", xgboost="Apache-2.0", realmlp="Apache-2.0 (pytabkit)",
                tabicl="BSD-3-Clause", tabpfn35="TABPFN-3.5 License v1.0 (non-commercial)", egc="repo",
                egc_refit="repo", memory="repo")


def make(name, task, seed=0, n_classes=2):
    return ZOO[name](task, seed, n_classes)
