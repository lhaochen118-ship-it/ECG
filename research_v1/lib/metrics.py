"""Metrics (runbook §3.2). ECE: 15 equal-width bins on the positive-class probability (binary) or the top-label
confidence (multiclass), fixed in advance."""
from __future__ import annotations

import numpy as np

EPS = 1e-15


def regression(y, p):
    e = np.asarray(p, float) - np.asarray(y, float)
    return dict(rmse=float(np.sqrt(np.mean(e ** 2))), mae=float(np.mean(np.abs(e))))


def ece(conf, correct, bins=15):
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(conf, edges[1:-1]), 0, bins - 1)
    tot = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            tot += m.mean() * abs(conf[m].mean() - correct[m].mean())
    return float(tot)


def classification(y, P):
    from sklearn.metrics import average_precision_score, balanced_accuracy_score, roc_auc_score
    y = np.asarray(y, int)
    P = np.clip(np.asarray(P, float), EPS, 1 - EPS)
    P = P / P.sum(1, keepdims=True)
    k = P.shape[1]
    out = dict(logloss=float(-np.mean(np.log(P[np.arange(len(y)), y]))),
               balanced_accuracy=float(balanced_accuracy_score(y, P.argmax(1))))
    if k == 2:
        p = P[:, 1]
        out["brier"] = float(np.mean((p - y) ** 2))
        out["ece"] = ece(p, y)
        if 0 < y.sum() < len(y):
            out["auroc"] = float(roc_auc_score(y, p))
            out["auprc"] = float(average_precision_score(y, p))
    else:
        Y = np.eye(k)[y]
        out["brier"] = float(np.mean(np.sum((P - Y) ** 2, 1)))
        out["ece"] = ece(P.max(1), P.argmax(1) == y)
    return out
