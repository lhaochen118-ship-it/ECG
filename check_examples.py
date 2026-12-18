"""Small deterministic checks for ECG V13/V14. No packages or data needed.
Run python check_examples.py without -O. These are not benchmark results.
"""
from fractions import Fraction as F
from itertools import product
from math import exp, log, sqrt, dist
from random import Random

if not __debug__:
    raise RuntimeError("Run without -O to enable checks.")


def sampling():
    pi = [F(1, 2)] * 2
    p = [F(7, 10), F(3, 10)]
    z = [F(3, 2), F(1, 2)]
    assert sum(p[i] * pi[i] / p[i] * z[i] for i in range(2)) == 1
    assert sum(p[i] * z[i] for i in range(2)) == F(6, 5)
    assert p[1] / pi[1] == F(3, 5)
    gain = [F(-1, 20), F(1, 5)]
    for release in product([0, 1], repeat=2):
        r = [p[i] * release[i] for i in range(2)]
        copied = [min(r[i], pi[i]) for i in range(2)]
        excess = [max(0, r[i] - pi[i]) for i in range(2)]
        assert sum(excess) == release[0] * F(1, 5)
        diff = sum((r[i] - copied[i]) * gain[i] for i in range(2))
        assert diff == sum(excess[i] * gain[i] for i in range(2))
        assert abs(diff) <= sum(excess)


def switching():
    p, s, d, q = F(4, 5), F(2, 5), F(-1, 5), F(1)
    def g(t):
        return t * (d + (1 - t) * q)
    assert g(s) == F(4, 25)
    assert g(p * s) - p * g(s) == p * (1 - p) * s * s * q
    fee = F(3, 100) * 8 / 128
    assert F(5, 1000) - fee < F(4, 1000) < F(7, 1000) - fee
    # Lowering both budgets once is equivalent to shifting log capital.
    def kappa(a, delta):
        return exp(-a - 2 * (1 - float(s))) * max(
            1 / (0.01 * delta),
            float(s) / (exp(1) * 128 * 0.00005 * delta * 2))
    assert abs(kappa(3, 0.5) - kappa(3 + log(0.5), 1)) < 1e-12


def duplicate():
    for t, count in product([1, 4, 24, 64], [2, 5, 20, 100]):
        p = t / (t + 1)
        mass, prior = 0.7, 0.4
        shares = [2 * j / (count * (count + 1)) for j in range(1, count + 1)]
        bound = prior ** (1 - p) * mass ** p
        def total(xs):
            return sum((prior * s) ** (1 - p) * x ** p for s, x in zip(shares, xs))
        assert abs(total([mass * s for s in shares]) - bound) < 1e-12
        assert total([mass / count] * count) <= bound + 1e-12
    # With a common prior, choosing a winning channel after the draw is invalid.
    # Disjoint bad events with probabilities 1/100 each give a union of 2/100.
    assert sum(i in (0, 1) for i in range(100)) == 2


def cover():
    m = 99
    a, b = (0.5, 0.0), (0.0, 0.5)
    stable_rank = (m * 0.25 + 0.25) / (m * 0.25)
    assert stable_rank < 1.02 and dist(b, (0, 0)) == 0.5
    rng = Random(1729)
    vs = [a, b] + [tuple(rng.uniform(-0.4, 0.4) for _ in range(3))[:2]
                   for _ in range(32)]
    for r, eps in product([0, 1, 2], [0.05, 0.2, 0.5]):
        points = [v[:r] for v in vs]
        delta = max(dist(v[r:], (0,) * (2-r)) for v in vs)
        centers = [0]
        while True:
            radii = [min(dist(v, points[j]) for j in centers) for v in points]
            if max(radii) <= eps:
                break
            centers.append(radii.index(max(radii)))
        assert len(centers) <= (1 + 2/eps) ** r + 1e-12
        for v in vs:
            j = min(centers, key=lambda k: dist(v[:r], points[k]))
            assert dist(v, vs[j]) <= sqrt(eps**2 + 4*delta**2) + 1e-12


def transfer():
    # Binary half Brier for forecast (q,1-q) and label (y,1-y).
    f = [0.5, 0.6, 0.3, 0.4]
    h = [0.4, 0.7, 0.6, 0.2]
    q = [0.9, 0.2, 0.1, 0.3]
    n = len(f)
    paths = 0
    for mask in product([0, 1], repeat=n):
        ids = [i for i in range(n) if mask[i]]
        if not ids:
            continue
        diff = [v - w for v, w in zip(q, h)]
        A = sum(max(2 * (h[i]-y) * diff[i] for y in (0, 1)) for i in ids)
        B = sum(diff[i]**2 for i in ids)
        for budget in [0.0, 0.02, 0.3, 10.0]:
            u = min(1, 2*budget/(A+sqrt(A*A+4*B*budget))) if budget else 0
            p = [w + u*v for w, v in zip(h, diff)]
            C = sum(max((p[i]-y)**2 - (h[i]-y)**2 for y in (0, 1)) for i in ids)
            assert abs(C - (u*A+u*u*B)) < 1e-12 and C <= budget + 1e-12
            worst = float("-inf")
            for ys in product([0, 1], repeat=len(ids)):
                def gain(pred):
                    return sum((f[i]-y)**2 - (pred[i]-y)**2
                               for i, y in zip(ids, ys)) / n
                loss = gain(h) - gain(p)
                worst = max(worst, n * loss)
                assert loss <= C/n + 1e-12
                assert abs(loss) <= 2*sqrt(len(ids)*budget)/n + 1e-12
                paths += 1
            assert abs(worst - C) < 1e-12
    assert paths == 320
    print("Binary transfer cases", paths)


def margin():
    rng = Random(42)
    for t in [1, 4, 24, 64]:
        for _ in range(100):
            h = rng.uniform(0.1, 2)
            u = rng.uniform(0, h/t)
            # Normalize to avoid loss of scale in powers.
            assert (1 - t*u/h) * ((t+1)*u/h)**t * (t+1) <= 1 + 1e-11
            v = h/(t+1)
            assert abs((h-t*v)/v-1) < 1e-11


if __name__ == "__main__":
    for check in (sampling, switching, margin, duplicate, cover, transfer):
        check()
        print("PASS", check.__name__)
