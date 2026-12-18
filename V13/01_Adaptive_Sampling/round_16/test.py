"""Independent optimisation checks on small generated problems and prefix checks."""
from policy import *
from scipy.optimize import minimize_scalar,minimize
import json
def brute(x,q,a,l,m):
    def obj(s):return min(x,np.exp(min(m-l*s,40.)))*s*(a-q*s)
    if a<=0:return 0.
    upper=min(1.,a/q) if q else 1.
    z=minimize_scalar(lambda s:-obj(s),bounds=(0,upper),method='bounded',options={'xatol':1e-13})
    return max(0.,obj(1.),-z.fun,obj(np.clip((m-np.log(x))/max(1e-15,l),0,1)))
def test():
    rng=np.random.default_rng(16017)
    err=0.;count=0
    for _ in range(512):
        x,q,a,l,m=rng.uniform([.05,0,-1,.001,-7],[4,20,40,12,9])
        if _%30==0:l=q=0.
        s,c=release(x,q,a,l,m)
        err=max(err,abs(x*c*s*(a-q*s)-brute(x,q,a,l,m)))
        assert c<=1 and 0<=s<=1 and x*c<=np.exp(m-l*s)+1e-11
    assert err<1e-7
    worst=0.;maxgap=0.;above=0
    for i in range(80):
        n=3+i%4
        p=rng.dirichlet(np.ones(n)*2)
        q=rng.uniform(.1,10,n)
        a=rng.uniform(-2,15,(n,3))
        l=rng.uniform(.05,7,(n,3))
        m=rng.uniform(-3,6,(n,3))
        prior=rng.dirichlet(np.ones(3),n)
        x,v=solve(*[z[None] for z in (p,q,a,l,m,prior)])
        def f(x):
            s,c=release(x[:,None],q[:,None],a,l,m)
            return -np.sum(p[:,None]*x[:,None]*prior*c*s*(a-q[:,None]*s))
        assert abs(f(x[0])+v[0,1])<1e-10
        ref=minimize(f,np.ones(n),method='SLSQP',bounds=[(.05,4.)]*n,constraints={'type':'eq','fun':lambda u:p@u-1},options={'ftol':1e-11,'maxiter':300})
        if not ref.success:
            ref=minimize(f,.9+.1*x[0],method='SLSQP',bounds=[(.05,4.)]*n,constraints={'type':'eq','fun':lambda u:p@u-1},options={'ftol':1e-10,'maxiter':1000})
        if ref.success:
            count+=1
            worst=max(worst,-ref.fun-v[0,1]);maxgap=max(maxgap,v[0,2])
            above=max(above,-ref.fun-v[0,1]-v[0,2])
    assert count>=70 and above<1e-7
    # Check the capital ratio against direct products and prefix-independent queries.
    nr=checks=0;worst_cap=0.
    for file in sorted(Path('packs/dev').glob('*npz'))[::47]:
        a=np.load(file);F,C,y=a['F'],a['C'],a['label']
        d,q,w=geometry(F,C)
        t=15
        obs=np.argsort(rng.exponential(size=(3,128))/w,axis=1)[:,:t]
        rem,pi,x,vals,stop,action,leaf,old=plan(F,C,obs,y[obs])
        Q,A,l,m,P=leaf
        for r in range(3):
            for pos in rng.choice(len(rem[r]),4,replace=False):
                j=rem[r,pos];history=list(obs[r])+[j]
                left=np.setdiff1d(np.arange(128),history)
                cap=1.;L=0.
                for b,i in enumerate(history):
                    R=np.r_[left,history[b:]]
                    H=w[R].sum()
                    actual=(d[history[b:],y[history[b:]]]).sum()
                    cap*=(1+.9*d[i,y[i]]/w[i])/(1+.9*actual/H)
                    L+=1/(H/.9+actual)
                worst_cap=max(worst_cap,abs(np.log(cap)-penalty(L)+L*q[left].sum()-m[r,pos,y[j]]))
                ss,coin=release(x[r,pos],Q[r,pos],A[r,pos,y[j]],l[r,pos,y[j]],m[r,pos,y[j]])
                E=np.eye(F.shape[1])[y[left]]
                G=(((F[left]-E)**2).sum()-((F[left]+ss*(C[left]-F[left])-E)**2).sum())/256
                exact=ss*(d[left,y[left]].sum()+(1-ss)*q[left].sum())/128
                assert abs(G-exact)<1e-12
                checks+=1
            nr+=1
    assert worst_cap<1e-9
    return dict(scalar=512,scalar_error=float(err),allocation=count,largest_reference_advantage=float(worst),
       max_dual_gap=float(maxgap),violation=float(above),prefixes=nr,capital_and_brier=checks,log_error=float(worst_cap))
if __name__=='__main__':
    z=test();print(z);(D/'test_results.json').write_text(json.dumps(z,indent=1))
