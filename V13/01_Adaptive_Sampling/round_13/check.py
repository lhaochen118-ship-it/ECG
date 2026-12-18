from fractions import Fraction as F
import itertools,json
from evaluate import *
from online import final_law
from scipy.optimize import linprog
from flow import allocate
def test():
    cases=0
    for n in range(4,8):
        pi=[F(i+1,n*(n+1)//2) for i in range(n)]
        p=pi[::-1]
        for labels in itertools.product([0,1],repeat=n):
            z=[F(1+y,2) for y in labels]
            assert sum(b*(a/b)*x for a,b,x in zip(pi,p,z))==sum(a*x for a,x in zip(pi,z))
            cases+=1
    assert sum(b*x for b,x in zip(p,z))==1
    assert F(7,10)*F(3,2)+F(3,10)*F(1,2)>1
    assert F(3,10)/F(1,2)==F(3,5) and F(7,10)-F(1,2)==F(1,5)
    row,data,clock=prep('new',0,'main',256,120120)
    z,h=paths(data,clock,BASELINE)
    a=h[z[:,0]>=24,:23][:10]
    d,q,w=data[0][:3]
    eta,rho,low=data[1][:3]
    F0,C,y,_=get(tuple(row[k] for k in idx),True)
    delta=geometry(F0,C)[0]
    u=np.array([np.setdiff1d(np.arange(N),s) for s in a])
    pi,p,m,*_=proposal(delta,q,w,eta,rho,low,a,u,d[a])
    err=0
    for j,s in enumerate(a):
        x,b,c=final_law(delta,q,w,eta,rho,low,s,u[j],d[s])
        err=max(err,abs(m[j]-c).max(),abs(p[j]-x).max())
    assert err<1e-9
    for e in [-1e-9,0,1e-9]:
        mass,step=actions(pi,pi,np.full_like(pi,e),np.ones_like(pi),.5)
        np.testing.assert_allclose(mass,pi*np.exp(min(0,e)),rtol=0,atol=1e-14)
        np.testing.assert_allclose(step,.5+max(0,e))
    # Independent LP for the greedy program in the absence of radial clipping.
    rng=np.random.default_rng(51)
    for case in range(60):
        pi0=np.full((1,6),1/6)
        m0=rng.uniform(-.16,.16,(1,6,3))
        m0[0,0]=-.15
        prior=rng.dirichlet(np.ones(3),6)[None]
        p0=allocate(pi0,m0,prior)
        caps=pi0.T*np.exp(m0[0])
        opt=linprog(np.r_[np.zeros(6),-prior.ravel()],A_ub=np.c_[-np.eye(6).repeat(3,0),np.eye(18)],b_ub=np.zeros(18),
            A_eq=[np.r_[np.ones(6),np.zeros(18)]],b_eq=[1],bounds=[(min(1/6,max(x)),4/6) for x in caps]+[(0,x) for x in caps.ravel()])
        assert opt.success and abs(opt.fun+(np.minimum(p0.T,caps)*prior[0]).sum())<1e-8
    ref=pd.read_csv(res/'coin_rows.csv.gz').query('arm=="UniformCoin" and budget==24').iloc[0]
    v=unit(('new',0,24,256,120120))[0]
    assert abs(v[-2]-ref.net)<1e-12
    return dict(fraction=cases,LP=60,margin_max_error=err,cell_error=abs(v[-2]-ref.net))
if __name__=='__main__':print(json.dumps(test()))
