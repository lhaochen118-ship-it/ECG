"""J2.7 — recovery of the consolidated structure (does G correspond to the true components of f?). Not blocking.

Registry: SYN-MIX, n in {1000, 5000}, 10 seeds. Baselines: ECL-v1, EBM (if installable: `interpret` is not
installed, so EBM is skipped). Metrics: precision_components, recall_components.
Success: "precision ≥ 0.9." Failure: "precision < 0.7."

True components (bench.synth.MIX_COMPONENTS): LIN0 = 3 x0, SHAPE1 = 2 sin(2 pi x1), SHAPE2 = 4 (x2-.5)^2,
PAIR34 = 2.5 sin(2 pi x3 x4), LOCAL567 = 2 exp(-4 sum_{5..7}(xj-.5)^2); x8..x14 are pure noise.
Block -> component matching (CONST is the intercept and is excluded from every count):
  * LIN -> LIN0 (the plan itself matches LIN with 3 x0, H19 smoke evidence);
  * SHAPE(j) / PAIR(j,k) -> the single true component whose feature set contains all block features;
    otherwise FALSE (a noise feature, or a pair spanning two components = a spurious interaction).
precision_components = matched unique certified specs / unique certified non-CONST specs (per run; None if the run
  certified no non-CONST block). Also reported: precision over step occurrences, and a lenient feature-level
  precision (block features all in x0..x7).
recall_components = true components hit by >= 1 matched certified block / 5; recall_strict additionally needs the
  interaction order (PAIR34 needs PAIR(3,4); LOCAL567 needs a PAIR inside {5,6,7}).
Rows per unit: EGC (certified steps), EGC-path (ungated OOF path, contrast), ECL-v1 (certified steps), same draw.
sigma = 1 (SYN-MIX default; the registry gives none).
"""
import itertools
import time

import numpy as np

from bench import synth
from experiments.jobs.common import ecl_v1, fit_egc

NS = (1000, 5000)
SEEDS = 10
SIGMA = 1.0
COMP = synth.MIX_COMPONENTS
SIGNAL = set(itertools.chain.from_iterable(COMP.values()))
_EST = {1000: 8.0, 5000: 40.0}


def units(cfg):
    return [dict(uid=f"n{n}-s{s}", n=n, seed=s, est_s=_EST[n]) for n in NS for s in range(SEEDS)]


def match(spec):
    """Component name, 'FALSE', or None (CONST)."""
    if spec.kind == "CONST":
        return None
    if spec.kind == "LIN":
        return "LIN0"
    f = set(spec.features)
    for name, feats in COMP.items():
        if f <= set(feats):
            return name
    return "FALSE"


def _strict_hit(spec, comp):
    feats = COMP[comp]
    if len(feats) == 1:
        return True
    return spec.kind == "PAIR" and set(spec.features) <= set(feats)


def score(specs):
    specs = [s for s in specs if s.kind != "CONST"]
    uniq = list(dict.fromkeys(specs))
    m_u = [match(s) for s in uniq]
    m_s = [match(s) for s in specs]
    feat_ok = [s.kind == "LIN" or set(s.features) <= SIGNAL for s in uniq]
    found = sorted({c for c in m_u if c != "FALSE"})
    found_strict = sorted({c for s, c in zip(uniq, m_u) if c != "FALSE" and _strict_hit(s, c)})
    return dict(blocks=[s.name() for s in specs], unique_blocks=[s.name() for s in uniq],
                n_blocks=len(specs), n_unique=len(uniq), n_false_unique=sum(c == "FALSE" for c in m_u),
                precision_components=(sum(c != "FALSE" for c in m_u) / len(uniq)) if uniq else None,
                precision_steps=(sum(c != "FALSE" for c in m_s) / len(specs)) if specs else None,
                precision_features=(sum(feat_ok) / len(uniq)) if uniq else None,
                recall_components=len(found) / len(COMP), recall_strict=len(found_strict) / len(COMP),
                components_found=found, components_found_strict=found_strict)


def run(u):
    rng = np.random.default_rng(27_000_000 + 1000 * NS.index(u["n"]) + u["seed"])
    X = synth.draw_mix(u["n"], rng)
    y = synth.f_mix(X) + SIGMA * rng.normal(size=u["n"])
    m = fit_egc(X, y, u["seed"])
    t0 = time.time()
    e = ecl_v1(X, y, u["seed"])
    t_ecl = time.time() - t0
    base = dict(n=u["n"], seed=u["seed"], sigma=SIGMA)
    return [dict(base, method="EGC", **score([s["spec"] for s in m.steps_]), fit_s=round(m.wall_fit_, 3)),
            dict(base, method="EGC-path", **score([s["spec"] for s in m.path_]), fit_s=round(m.wall_fit_, 3)),
            dict(base, method="ECL-v1", **score([s["spec"] for s in e.steps_]), fit_s=round(t_ecl, 3))]


def _jaccard_stability(sets):
    pairs = [(a, b) for a, b in itertools.combinations(sets, 2) if a or b]
    return float(np.mean([len(a & b) / len(a | b) for a, b in pairs])) if pairs else None


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J2.7") == "J2.7"]
    complete = all(sum(1 for r in rows if r["method"] == "EGC" and r["n"] == n) == SEEDS for n in NS)
    table = {}
    for meth in ("EGC", "EGC-path", "ECL-v1"):
        for n in NS:
            rs = [r for r in rows if r["method"] == meth and r["n"] == n]
            if not rs:
                continue
            pm = lambda k: (float(np.mean([r[k] for r in rs if r[k] is not None]))
                            if any(r[k] is not None for r in rs) else None)
            tp = sum(r["n_unique"] - r["n_false_unique"] for r in rs)
            nu = sum(r["n_unique"] for r in rs)
            table[f"{meth}-n{n}"] = dict(
                runs=len(rs), runs_with_blocks=sum(r["precision_components"] is not None for r in rs),
                precision_components=pm("precision_components"), precision_pooled=(tp / nu) if nu else None,
                precision_steps=pm("precision_steps"), precision_features=pm("precision_features"),
                recall_components=pm("recall_components"), recall_strict=pm("recall_strict"),
                mean_unique_blocks=pm("n_unique"),
                stability_jaccard=_jaccard_stability([set(r["unique_blocks"]) for r in rs]))
    prec = [table.get(f"EGC-n{n}", {}).get("precision_components") for n in NS]
    if not complete or any(p is None for p in prec):
        result = "FAIL" if any(p is not None and p < 0.7 for p in prec) else "INFO"
    elif all(p >= 0.9 for p in prec):
        result = "PASS"
    elif any(p < 0.7 for p in prec):
        result = "FAIL"
    else:
        result = "INFO"
    lenient = [table.get(f"EGC-n{n}", {}).get("precision_features") for n in NS]
    result_features = ("PASS" if complete and all(p is not None and p >= 0.9 for p in lenient) else
                       "FAIL" if any(p is not None and p < 0.7 for p in lenient) else "INFO")
    return dict(gate=None, result=result, complete=complete, egc_precision=dict(zip(map(str, NS), prec)),
                result_feature_level=result_features, egc_precision_features=dict(zip(map(str, NS), lenient)),
                table=table,
                rule="EGC precision_components (mean over seeds, unique certified non-CONST blocks matched to a "
                     "single true SYN-MIX component) >= 0.9 at n=1000 and n=5000 -> PASS; < 0.7 at any n -> FAIL; "
                     "otherwise INFO (between the registry's success and failure thresholds)")
