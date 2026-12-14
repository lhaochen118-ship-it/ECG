"""Inductive-bias blocks (candidate library H) for ECL v1.0.

Every candidate is described by a hashable spec (kind, features) and is fitted
to pseudo-residuals r on S only. A fitted block predicts h(x); the learner adds
eta * clip(h(x), -H, H) where H is fixed from S (part of the candidate).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn import config_context
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.kernel_approximation import RBFSampler
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

KINDS = ("CONST", "LIN", "SHAPE", "PAIR", "TREE", "GBLOCK", "RFF")


@dataclass(frozen=True)
class Spec:
    kind: str
    features: tuple = ()

    def name(self) -> str:
        if self.features:
            return f"{self.kind}({','.join(map(str, self.features))})"
        return self.kind


class _Const:
    def fit(self, X, r):
        self.c = float(np.mean(r))
        return self

    def predict(self, X):
        return np.full(X.shape[0], self.c)


def _f32(X, cols):
    """Column block as C-contiguous float32: exactly the array sklearn's tree builds internally."""
    return np.ascontiguousarray(X[:, cols], dtype=np.float32)


class _Cols:
    """Restrict a decision tree to a subset of columns.

    Optimised (results identical to the reference, tests/test_equivalence.py): sklearn trees always
    cast X to float32, so we cast once and call fit/predict with check_input=False, which skips
    ~60% of the per-call overhead (input validation). Blocks with NaN keep the validated path,
    because the missing-value mask is only computed when check_input=True.
    """

    def __init__(self, est, cols):
        self.est, self.cols = est, list(cols)

    def fit(self, X, r):
        Xc = _f32(X, self.cols)
        self._fast = not np.isnan(Xc).any()
        with config_context(skip_parameter_validation=True):
            if self._fast:
                self.est.fit(Xc, np.ascontiguousarray(r, dtype=np.float64), check_input=False)
            else:
                self.est.fit(Xc, r)
        return self

    def predict(self, X):
        Xc = _f32(X, self.cols)
        if self._fast and not np.isnan(Xc).any():
            return self.est.predict(Xc, check_input=False)
        return self.est.predict(Xc)


def make_block(spec: Spec, n_fit: int, d: int, seed: int):
    msl = max(5, n_fit // 50)
    if spec.kind == "CONST":
        return _Const()
    if spec.kind == "LIN":
        return make_pipeline(SimpleImputer(), StandardScaler(),
                             RidgeCV(alphas=np.logspace(-3, 3, 7)))
    if spec.kind in ("SHAPE", "PAIR"):
        return _Cols(DecisionTreeRegressor(max_leaf_nodes=16, min_samples_leaf=msl,
                                           random_state=seed), spec.features)
    if spec.kind == "TREE":
        return DecisionTreeRegressor(max_depth=3, min_samples_leaf=msl, random_state=seed)
    if spec.kind == "GBLOCK":
        return HistGradientBoostingRegressor(max_iter=20, learning_rate=0.1, max_depth=3,
                                             min_samples_leaf=msl, early_stopping=False,
                                             random_state=seed)
    if spec.kind == "RFF":
        return make_pipeline(SimpleImputer(), StandardScaler(),
                             RBFSampler(gamma=0.5 / max(d, 1), n_components=200,
                                        random_state=seed),
                             RidgeCV(alphas=np.logspace(-2, 4, 7)))
    raise ValueError(spec.kind)


def base_library(d: int, kinds=("CONST", "LIN", "SHAPE", "TREE", "GBLOCK", "RFF")):
    specs = []
    for k in kinds:
        if k == "SHAPE":
            specs += [Spec("SHAPE", (j,)) for j in range(d)]
        elif k != "PAIR":
            specs.append(Spec(k))
    return specs


def pair_library(top_features, max_pairs: int = 15):
    f = list(top_features)
    pairs = [Spec("PAIR", (f[i], f[j])) for i in range(len(f)) for j in range(i + 1, len(f))]
    return pairs[:max_pairs]
