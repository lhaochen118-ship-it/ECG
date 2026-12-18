import numpy as np,ctypes as ct
from scipy.optimize import linprog
from pathlib import Path
fn=ct.CDLL(str(Path(__file__).with_name('pair.so'))).solve
arr=np.ctypeslib.ndpointer(dtype='d',flags='C_CONTIGUOUS')
fn.argtypes=[ct.c_int]*4+[arr]*4+[ct.c_double,ct.c_double,ct.c_int,arr]
fn.restype=ct.c_int
def transport(q,r,t,c,protect=True):
    R,I,J=q.shape
    K=r.shape[2]
    assert r.shape==(R,I,K) and t.shape==(R,J,K) and c.shape==(R,I,K,J,K)
    x=np.empty(c.shape[:-1])
    assert fn(R,I,J,K,*[np.ascontiguousarray(a,dtype='d') for a in (q,r,t,c)],.05,4.,int(protect),x)==0
    sums=x.sum(3)
    assert np.max(abs(sums-sums[:,:,:1]))<1e-11
    assert np.max(abs(sums[:,:,0].sum(1)-q.sum((1,2))))<1e-11
    assert (x+1e-13>=.05*q[:,:,None,:]).all() and (x<=4*q[:,:,None,:]+1e-13).all()
    if protect:assert (x+1e-13>=np.minimum(q[:,:,None,:],c.max(4))).all()
    return x
def oracle(q,r,t,c,protect):
    I,K,J,_=c.shape
    n=I*K*J
    prob=r[:,:,None,None]*t[None,None,:,:]
    lo=np.broadcast_to(.05*q[:,None,:],(I,K,J))
    if protect:lo=np.maximum(lo,np.minimum(q[:,None,:],c.max(3)))
    bounds=list(zip(lo.ravel(),np.broadcast_to(4*q[:,None,:],lo.shape).ravel()))+[(0,v) for v in c.ravel()]
    A=np.eye(n).reshape(I,K,J,n).sum(2)
    eq=np.vstack([A[:,0].sum(0),(A[:,1:]-A[:,:1]).reshape(-1,n)])
    ans=linprog(np.r_[np.zeros(n),-prob.ravel()],A_ub=np.c_[-np.eye(n).repeat(K,0),np.eye(n*K)],
       b_ub=np.zeros(n*K),A_eq=np.pad(eq,((0,0),(0,n*K))),b_eq=np.r_[q.sum(),np.zeros(len(eq)-1)],bounds=bounds)
    assert ans.success
    return -ans.fun
if __name__=='__main__':
    rng=np.random.default_rng(4401)
    worst=0;count=0
    for n in range(4,8):
        for K in (2,3,4):
            for rep in range(8):
                p=rng.dirichlet(np.ones(n))
                q=p[:,None]*p[None,:]/(1-p[:,None])
                np.fill_diagonal(q,0)
                r=rng.dirichlet(np.ones(K),n)
                t=r if rep%2 else rng.dirichlet(np.ones(K),n)
                c=q[:,None,:,None]*np.exp(rng.normal(size=(n,K,n,K)))
                for protect in (False,True):
                    x=transport(q[None],r[None],t[None],c[None],protect)[0]
                    val=(r[:,:,None,None]*t[None,None,:,:]*np.minimum(x[:,:,:,None],c)).sum()
                    opt=oracle(q,r,t,c,protect)
                    worst=max(worst,abs(opt-val));count+=1
    print('LP checks',count,'worst gap',worst)
    assert worst<1e-8
