"""Reference only: finite fixed-design certificate. No model fitting or I/O."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize

def finite(x, name="array"):
    v=np.asarray(x,dtype=np.float64)
    if not np.all(np.isfinite(v)): raise ValueError("nonfinite "+name)
    return v

def nonneg(x,name):
    if not np.isfinite(x) or x<0: raise ValueError("invalid "+name)

def bounded01(x):
    v=finite(x)
    if np.any(v<0) or np.any(v>1): raise ValueError("outside [0,1]")
    return v

def project_simplex_cap(a):
    a=finite(a,"a")
    if a.ndim!=1 or not a.size: raise ValueError("shape a")
    x=np.maximum(a,0)
    if x.sum()<=1: return x
    u=np.sort(a)[::-1]
    t=(np.cumsum(u)-1)/np.arange(1,len(u)+1)
    idx=np.flatnonzero(u>t)
    x=np.maximum(a-t[idx[-1]],0)
    return x/max(1.,x.sum())

def check_a(a,k):
    a=finite(a,"a")
    if a.shape!=(k,) or np.any(a<0) or a.sum()>1+1e-12: raise ValueError("not in simplex cap")
    return a

def predict(f, candidates, a):
    f=bounded01(f); c=bounded01(candidates)
    if f.ndim!=1 or c.ndim!=2 or c.shape[0]!=f.size: raise ValueError("prediction shape")
    a=check_a(a,c.shape[1])
    if not np.any(a): return f.copy()
    return f+(c-f[:,None])@a

def noise_radius(alpha,sigma,k):
    if not np.isfinite(alpha) or not 0<alpha<1 or int(k)!=k or k<0: raise ValueError("bad alpha/rank")
    nonneg(sigma,"sigma")
    return 2*sigma*np.sqrt(np.log(1/alpha)+.5*k*np.log(2))

def population_terms(k,m,delta):
    if (k<1 or m<1 or int(k)!=k or int(m)!=m or not np.isfinite(delta)
        or not 0<delta<1): raise ValueError("bad population params")
    return np.sqrt(2*np.log(4*k/delta)/m),np.sqrt(2*np.log(4*k*k/delta)/m)

def sharp_tv_penalty(B,kappa):
    nonneg(B,"B")
    if not np.isfinite(kappa) or kappa<1: raise ValueError("bad ratio")
    s=np.sqrt(kappa)
    return 2*B*(s-1)/(s+1)

@dataclass(frozen=True)
class Prepared:
    phi: np.ndarray
    D: np.ndarray
    Q: np.ndarray
    C: np.ndarray
    W: np.ndarray
    M: np.ndarray
    b0: np.ndarray
    m0s: np.ndarray
    fT: np.ndarray
    R: float
    eps_s: float
    eps_t: float
    radius: float
    alpha: float
    delta: float
    mode: str
    assumption_status: str

def prepare(phi,phiT,fT,candidatesT,m0s,m0T,R,eps_s,eps_t,
            lambda0=.001,alpha=.05,delta=0,mode="batch",
            assumption_status="DECLARED_SENSITIVITY"):
    # No validation labels or target labels accepted.
    phi=finite(phi); pt=finite(phiT)
    fT=bounded01(fT); c=bounded01(candidatesT)
    m0s=bounded01(m0s); m0T=bounded01(m0T)
    if phi.ndim!=2 or pt.ndim!=2 or c.ndim!=2 or fT.ndim!=1: raise ValueError("bad dimensionality")
    n,r=phi.shape; m,k=c.shape
    if n<1 or m<1 or k<1 or pt.shape!=(m,r) or m0s.shape!=(n,) or m0T.shape!=(m,) or fT.shape!=(m,):
        raise ValueError("bad shape")
    for val,name in [(R,"R"),(eps_s,"eps_s"),(eps_t,"eps_t")]: nonneg(val,name)
    if not 0<lambda0<np.inf: raise ValueError("bad lambda0")
    if assumption_status not in {"KNOWN_VALID","DECLARED_SENSITIVITY","INVALID_UNKNOWN"}: raise ValueError("status")
    if mode not in {"batch","population"}: raise ValueError("mode")
    if not 0<alpha<1 or not 0<=delta<1 or alpha+delta>0.05+1e-12: raise ValueError("budget")
    if mode=="population" and delta<=0 or mode=="batch" and delta!=0: raise ValueError("delta and mode")
    if np.any(np.linalg.norm(phi,axis=1)>1+1e-10) or np.any(np.linalg.norm(pt,axis=1)>1+1e-10): raise ValueError("feature norm")
    D=c-fT[:,None]; Q=D.T@D/m; C=D.T@pt/m
    W=phi@np.linalg.solve(phi.T@phi+n*lambda0*np.eye(r),C.T) if r else np.zeros((n,k))
    M=C.T-phi.T@W; b0=D.T@(m0T-fT)/m
    radius=noise_radius(alpha,.5,min(n,r,k)) # provable upper bound, not numeric rank
    arrays=[phi,D,Q,C,W,M,b0,m0s,fT]
    arrays=[finite(x).copy() for x in arrays]
    for x in arrays: x.flags.writeable=False
    return Prepared(*arrays,R,eps_s,eps_t,radius,alpha,delta,mode,assumption_status)

def penalties(p,a):
    a=check_a(a,p.D.shape[1]); w=p.W@a
    vals=np.array([p.R*np.linalg.norm(p.M@a),p.eps_s*np.abs(w).sum(),
                   p.eps_t*np.abs(p.D@a).mean(),p.radius*np.linalg.norm(w)])
    return finite(vals)

def b_estimate(p,y):
    y=bounded01(y)
    if y.shape!=p.m0s.shape: raise ValueError("label shape")
    return finite(p.b0+p.W.T@(y-p.m0s))

def lcb(p,bhat,a):
    a=check_a(a,p.D.shape[1]); bhat=finite(bhat)
    if bhat.shape!=a.shape: raise ValueError("bhat shape")
    result=2*a@bhat-a@p.Q@a-2*penalties(p,a).sum()
    if p.mode=="population":
        tb,tq=population_terms(len(a),len(p.D),p.delta)
        result-=2*tb*a.sum()+tq*a.sum()**2
    if not np.isfinite(result): raise ValueError("bad bound")
    return float(result)

def certify(p,y,gamma=0,tol=1e-8):
    # SLSQP proposes, but final recomputation is authoritative.
    nonneg(gamma,"gamma"); nonneg(tol,"tol")
    if p.assumption_status=="INVALID_UNKNOWN":
        return {"a":np.zeros(p.D.shape[1]),"lcb":0.,"status":"ABSTAIN_ASSUMPTION"}
    bhat=b_estimate(p,y); k=len(bhat)
    # Evaluate projections inside objective to tolerate solver roundoff.
    def objective(x): return -lcb(p,bhat,project_simplex_cap(x))
    starts=[np.zeros(k),np.full(k,0.5/k)]+[np.eye(k)[i] for i in range(k)]
    best=np.zeros(k); score=0.
    for start in starts:
        sol=minimize(objective,start,method="SLSQP",bounds=[(0,1)]*k,
                     constraints=[{"type":"ineq","fun":lambda a:1-a.sum()}],
                     options={"maxiter":200,"ftol":1e-11})
        for proposal in [start,sol.x]:
            a=project_simplex_cap(proposal); val=lcb(p,bhat,a)
            if val>score: best,score=a,val
    if score<=gamma+tol:
        return {"a":np.zeros(k),"lcb":0.,"proposed_lcb":score,"status":"NO_UPDATE"}
    # Scope matters: known-valid and sensitivity claims cannot be conflated.
    return {"a":best,"lcb":score,
            "status":"CERTIFIED_KNOWN_MODEL" if p.assumption_status=="KNOWN_VALID" else "ASSUMPTION_CONDITIONAL",
            "penalties":penalties(p,best),"solver":"SLSQP feasible recomputation, optimality not guaranteed"}

def oracle_gain(p,mT,a):
    mu=bounded01(mT); a=check_a(a,p.D.shape[1])
    if mu.shape!=p.fT.shape: raise ValueError("oracle shape")
    patch=p.D@a
    return float(np.mean(2*patch*(mu-p.fT)-patch**2))
