import numpy as np,json
from itertools import product,permutations
from geometry import points,cover,order,project,transfer,cdist
from solve import state,solve,evaluate
from pathlib import Path
def binary(x):
    return np.stack([x,1-x],axis=-1)
def test():
    rng=np.random.default_rng(142)
    count=geo=wealth=0
    for n in range(2,9):
        binary_words=np.array(list(product(range(2),repeat=n)))
        masks=binary_words.astype(float)
        E=np.eye(2)[binary_words]
        F=binary(np.full(n,.5))
        x=rng.random(n)
        A,B=np.eye(n)[:2]*.5+.5
        for U in [np.array([x,x,x,1-x]),np.array([x,x+1e-8*(1-x),1-x]),
                  np.array([A]*5+[B]),np.full((6,n),.5)]:
            C=binary(U)
            C=C[order(C)]
            X=points(F,C)
            D=X@X.T
            d=D.diagonal()
            assert abs(cdist(X,X)**2-(d[:,None]+d-2*D)).max()<1e-10
            assert len(cover(X,X,0)[0])==len(np.unique(X,axis=0))
            for r,eps in product([0,1,2,4,8,16,None],[.01,.03,.1]):
                Y,delta=project(X,r)
                c,g,rad,R=cover(X,Y,eps)
                assert len(set(c))==len(c) and rad<=eps+1e-10
                assert np.log(len(c))<=Y.shape[1]*np.log1p(2/eps)+1e-10
                assert R<=np.hypot(eps,2*delta)+1e-10
                assert np.all(np.linalg.norm(Y-Y[c[g]],axis=1)<=eps+1e-10)
                geo+=1
            Y,_=project(X,1)
            c,g,_,R=cover(X,Y,.03)
            z=rng.dirichlet(np.ones(len(X)+1))[:-1]
            m=np.bincount(g,weights=z)
            assert abs(m.sum()-z.sum())<1e-13
            P=F+np.einsum('k,kic->ic',z,C-F)
            H=F+np.einsum('k,kic->ic',m,C[c]-F)
            cost=transfer(P,H)@masks.T
            loss=((P-E)**2-(H-E)**2).sum(-1)/2@masks.T
            assert np.max(abs(loss.max(0)-cost))<1e-10 and cost.min()>=-1e-10
            assert np.max(abs(loss)/n-2*z.sum()*R*np.sqrt(masks.mean(1)))<1e-10
            assert not transfer(P,P).any()
            count+=loss.size
        # Independent moving-truth audit over all two-draw histories and labels.
        C=binary(np.stack([A,B]))
        V=(C-F).transpose(1,0,2)
        q=(V*V).sum(2)/2
        w=np.linspace(1.,2.,n)
        et=np.array([.9,.8])
        for rho in (0,1):
            W=np.zeros((len(E),2))
            d=np.einsum('nic,ikc->nik',E-F,V)-q
            for i,j in permutations(range(n),2):
                pr=w[i]/w.sum()*w[j]/(w.sum()-w[i])
                u=d+rho*q
                W+=pr*(1+et*u[:,i]/w[i])/(1+et*u.sum(1)/w.sum())*(1+et*u[:,j]/w[j])/(1+et*(u.sum(1)-u[:,i])/(w.sum()-w[i]))
                wealth+=len(E)
            assert abs(W-1).max()<1e-12
    F=binary(np.array([.5,.5]))
    C=binary(np.array([[1.,.5]]*99+[[.5,1.]]))
    X=points(F,C)
    sig=np.linalg.svd(X,compute_uv=False)
    sr=(sig@sig)/sig[0]**2
    assert abs(sr-100/99)<1e-12 and abs(project(X,1)[1]-1/np.sqrt(8))<1e-12
    assert len(cover(X,X,0)[0])==2
    # label 1 on row 0, label 0 on row 1
    E=np.eye(2)[[1,0]]
    gain=(((F-E)**2-(C-E)**2).sum((1,2))/4)
    assert gain[0]<0 and gain[-1]==.125
    # Finite grid and exact grouping identity, no hidden labels
    grid=np.array([(i,j) for i in range(101) for j in range(101-i)])/100
    for _ in range(30):
        M=rng.normal(size=(2,5))
        B=(M@M.T)[None]/2
        a=rng.normal(6,3,(1,2))
        z=rng.uniform(.1,1,(1,2))
        Q=B[0].diagonal()[None]
        S=state(a,z,Q,B,24)
        x,h,gap=solve(S,100)
        assert h[0]+gap[0]+1e-9>=evaluate(S,grid).max()
        idx=np.r_[np.zeros(99,int),1]
        pi=np.r_[np.full(99,.5/99),.5]
        S2=state(a[:,idx],z[:,idx],Q[:,idx],B[:,idx][:,:,idx],24,pi)
        assert abs(evaluate(S2,x[:,idx]*2*pi)-h)<1e-10
    return dict(geometry=geo,label_masks=count,wealth_paths=wealth,rare_rank=sr,
                gain_A=gain[0],gain_B=gain[-1],grid_and_duplicate=30)
if __name__=='__main__':
    print(json.dumps(test(),indent=2))
