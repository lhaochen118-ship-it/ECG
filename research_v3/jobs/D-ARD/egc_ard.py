"""EGC with an ARD memory (M2: GP-ARD length scales by marginal likelihood on an 800-row subsample of the memory's OWN
context, 50 Adam steps, then LOO kernel ridge) — D3. ARDMemory has KernelMemory's interface; it never sees data
outside the context it is built on (S, or a fold-train part of S), so y_V is used only by the certification engine."""
import importlib.util
from pathlib import Path
import numpy as np
from sklearn.model_selection import KFold, train_test_split
from ecl import egc as E
from ecl.losses import HuberLoss

ROOT = Path(__file__).resolve().parents[3]
_s = importlib.util.spec_from_file_location("x1b", ROOT / "research_v2/jobs/X1b-D03R-CHEAP/sim_x1b.py")
x1b = importlib.util.module_from_spec(_s); _s.loader.exec_module(x1b)
LAMS = (1e-3, 1e-2, 1e-1, 1.0, 10.0)


class ARDMemory:
    def __init__(self, Xc, y0, seed=0, familiarity=True, m=800, steps=50):
        self.mu = np.nanmean(Xc, 0); self.sd = np.nanstd(Xc, 0) + 1e-12
        Z = self._z0(Xc)
        self.ls = x1b.ard_grad(Z, np.asarray(y0, float), np.random.default_rng(99_000_000 + seed), m=m, steps=steps)
        self.Zc = Z / self.ls
        K = np.exp(-0.5 * x1b.d03.sqd(self.Zc, self.Zc))
        evals, evecs = np.linalg.eigh(K); r = y0 - y0.mean(); best = None
        for lam in LAMS:
            Hd = np.einsum("ij,j,ij->i", evecs, evals / (evals + lam), evecs)
            fit = evecs @ ((evals / (evals + lam)) * (evecs.T @ r))
            loo = np.mean(((r - fit) / np.maximum(1 - Hd, 1e-6)) ** 2)
            if best is None or loo < best[0]: best = (loo, lam)
        self.lam = best[1]
        self.A = evecs @ np.diag(1.0 / (evals + self.lam)) @ evecs.T
        self.familiarity = familiarity
        self.q = float(np.quantile(K.mean(1), 0.05))

    def _z0(self, X): return np.nan_to_num((np.asarray(X, float) - self.mu) / self.sd)

    def weights(self, Xq):
        Kq = np.exp(-0.5 * x1b.d03.sqd(self._z0(Xq) / self.ls, self.Zc))
        W = Kq @ self.A
        if self.familiarity:
            W = W * np.clip(Kq.mean(1) / self.q, 0.0, 1.0)[:, None]
        return W


class EGCM(E.EGC):
    """EGC whose memory class is configurable (KernelMemory = EGC(B0), ARDMemory = EGC(M2)).
    _init_folds/fit are EGC's code with the memory constructor replaced; nothing else changes."""

    def __init__(self, mem="B0", **kw):
        self.mem = mem; super().__init__(**kw)

    def _M(self, Xc, y0):
        cls = E.KernelMemory if self.mem == "B0" else ARDMemory
        return cls(Xc, y0, seed=self.random_state, familiarity=self.familiarity)

    def _init_folds(self, yS):
        XS = self._XS; XS32 = XS.astype(np.float32); self._fold_state = []
        for tr, te in self._folds:
            mem = self._M(XS[tr], yS[tr])
            self._fold_state.append(dict(tr=tr, te=te, W=mem.weights(XS[te]), Xtr=XS[tr], Xte=XS[te],
                                         Xtr32=XS32[tr], Xte32=XS32[te], G_tr=np.full(len(tr), self.f0_),
                                         G_te=np.full(len(te), self.f0_)))
        self._cache = None

    def fit(self, X, y):
        import time
        t0 = time.time()
        X, y = np.asarray(X, float), np.asarray(y, float)
        XS, XV, yS, yV = train_test_split(X, y, test_size=self.val_frac, random_state=self.random_state)
        self._XS, self._yS = XS, yS
        self.loss_ = HuberLoss.from_targets(yS); self.f0_ = self.loss_.init_score(yS)
        self._folds = list(KFold(self.n_folds, shuffle=True, random_state=self.random_state).split(XS))
        self.memory_ = self._M(XS, yS)
        self._WSS = self.memory_.weights(XS); self._WVS = self.memory_.weights(XV)
        uV0 = self.f0_ + self._WVS @ (yS - self.f0_)
        self.steps_, self.certificate_, self.segments_ = [], [], []
        self.n_S_, self.n_V_ = len(yS), len(yV)
        built = {k: self._build_path(XS, yS, XV, kinds) for k, kinds in self.families.items()}
        self.family_ = min(built, key=lambda k: min(built[k]["curve"]))
        self.oof_curves_ = {k: v["curve"] for k, v in built.items()}
        self._cert_data = (built[self.family_], yS, yV, uV0)
        self._certify_path(*self._cert_data)
        self.fit_time_ = time.time() - t0
        self.n_proposed_ = len(built[self.family_]["path"])
        return self

    def memory_only(self, Xq):
        """Reference system f0 ⊕ F on S (what certification compares against)."""
        return self.f0_ + self.memory_.weights(np.asarray(Xq, float)) @ (self._yS - self.f0_)
