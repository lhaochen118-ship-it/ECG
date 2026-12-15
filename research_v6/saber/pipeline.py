"""End-to-end SABER pipeline on one labelled dataset split (used by W1 A0-01..04/18/19 and W3).

Order of operations enforces the data-role contract (spec §2.1, §9):
  F <- H ; partition <- F(U_S^design) ; G, M_j <- S only ; gate <- U_S^design counts + S counts ;
  Q <- U_T^mass counts ; L_{j,a} <- V labels ; predictor frozen ; THEN T_eval labels opened.
"""
from __future__ import annotations

import inspect

import numpy as np

from research_v6.common.core import hash_array, hash_model
from research_v6.saber.certificate import certify, deployed_scales
from research_v6.saber.local_patch import apply_local_patch, huber
from research_v6.saber.partition import FScorePartition, support_gate
from research_v6.saber.path_only_builder import SABERPathOnlyBuilder

assert "y_V" not in inspect.signature(SABERPathOnlyBuilder.fit_path).parameters
assert "X_V" not in inspect.signature(SABERPathOnlyBuilder.fit_path).parameters


def build(F, X_Sdesign, X_S, y_S, J_in=4, seed=0, shape_features=None, partition=None, part_values=None):
    """Everything fixed before V labels. Returns a frozen 'plan' dict (no V/T information inside)."""
    h0 = hash_model(F)
    if partition is None:
        partition = FScorePartition(J_in).fit(F.predict(X_Sdesign))
        assign = lambda X, vals=None: partition.assign(F.predict(X))  # noqa: E731
    else:
        assign = lambda X, vals=None: partition.assign(vals)          # noqa: E731
    dv = None if part_values is None else part_values["design"]
    sv = None if part_values is None else part_values["S"]
    bin_design, bin_S = assign(X_Sdesign, dv), assign(X_S, sv)
    b = SABERPathOnlyBuilder(random_state=seed, shape_features=shape_features)
    b.fit_path(F, X_S, y_S, bin_S, partition.J)
    A, pl, cnt, nS = support_gate(bin_design, bin_S, partition.J, h=partition.h_)
    if hash_model(F) != h0:
        raise RuntimeError("F mutated")
    plan = dict(F=F, F_hash=h0, partition=partition, assign=assign, builder=b, caps=b.caps_, active=A,
                p_low=pl, design_counts=cnt, n_S_bin=nS, h=partition.h_, huber_delta=float(b.loss_.delta))
    plan["plan_hash"] = hash_array(np.r_[b.caps_, A.astype(float), partition.h_[np.isfinite(partition.h_)],
                                         [plan["huber_delta"]], [hash(str(b.signature()))]])
    return plan


def certify_plan(plan, X_V, y_V, X_mass, Lw, alpha=0.025, delta=0.025, gamma=0.0, scales=None, vals=None):
    F, G = plan["F"], plan["builder"]
    bV = plan["assign"](X_V, None if vals is None else vals["V"])
    bM = plan["assign"](X_mass, None if vals is None else vals["mass"])
    counts = np.bincount(bM, minlength=plan["partition"].J)
    kw = {} if scales is None else dict(scales=scales)
    cert = certify(np.asarray(y_V, float), F.predict(X_V), G.G(X_V), bV, plan["active"], plan["caps"],
                   plan["huber_delta"], counts, Lw, plan["h"], alpha=alpha, delta=delta, gamma=gamma, **kw)
    cert["mass_counts"] = counts
    return cert


def predict(plan, cert, X, vals=None):
    b = plan["assign"](X, vals)
    return apply_local_patch(plan["F"].predict(X), plan["builder"].G(X), b, deployed_scales(cert), plan["caps"])


def target_eval(plan, cert, X_T, y_T, vals=None):
    """Opened only after cert is frozen."""
    F = plan["F"]
    pF = F.predict(X_T)
    p = predict(plan, cert, X_T, vals)
    d = plan["huber_delta"]
    return dict(gain=float(np.mean(huber(y_T, pF, d) - huber(y_T, p, d))),
                rmse=float(np.sqrt(np.mean((y_T - p) ** 2))), mae=float(np.mean(np.abs(y_T - p))))
