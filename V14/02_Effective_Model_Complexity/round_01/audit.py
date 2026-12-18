import numpy as np
from engine import indices,prepare,public,query_prefix,decide
from geometry import clusters
from solve import state,solve,evaluate
from api import prefix
from run import design

def score(F,y,pub,pi,I,out):
    V,o,q,w,rho,eta=pub
    X,h,L,gap,_,_=out
    n=len(F)
    mask=np.ones((len(I),n))
    mask[np.arange(len(I))[:,None],I]=0
    truth=np.eye(F.shape[1])[y]
    d=V[np.arange(n),:,y]+o
    H=w.sum()-w[I].cumsum(1)+w[I]
    U=d+rho*q
    before=U.sum(0)-(U[I].cumsum(1)-U[I])
    W=((1+eta*U[I]/w[I,None])/(1+eta*before/H[:,:,None])).prod(1)@pi
    diff=np.einsum('rk,ikc->ric',X,V)
    P=F+diff
    direct=(((F-truth)**2-(P-truth)**2).sum(-1)*mask).sum(1)/(2*n)
    G=((X*(mask@(d+q))).sum(1)-.5*((diff**2).sum(-1)*mask).sum(1))/n
    assert abs(G-direct).max()<1e-10
    live=X.sum(1)>0
    assert np.all((live&(G<=L))<=.01*W+1e-9)
    assert np.all(L-G<=.00005*W+1e-9)
    return G,live,mask

def oracle(F,C,y,mask):
    V=C-F
    A=mask@np.einsum('ic,kic->ik',np.eye(F.shape[1])[y]-F,V)
    B=mask@(V**2).sum(-1).T/2
    s=np.clip(A/np.maximum(2*B,1e-25),0,1)
    return ((A-B*s)*s).max(1)/len(F)

def test():
    rng=np.random.default_rng(142)
    for j in range(16):
        F=rng.dirichlet([1,1,1],128)
        C=rng.dirichlet([1,1,1],(100,128))
        y=rng.integers(0,3,128)
        key=j*4
        bank,info=clusters(F,C,j)
        full,prior=public(F,C,key,'anchor')
        clk=rng.exponential(size=(3,128))
        I=indices(clk,full[3])
        allowed={(r,i):y[i] for r,row in enumerate(I) for i in row}
        Y=query_prefix(I,lambda r,i:allowed.pop((r,i)),3)
        assert not allowed
        ix=np.r_[0,1+np.array(info['centers'].split('.'),int)]
        pub,pi=prepare(F,C.mean(0),bank['Cover'],key,full[3])
        assert np.allclose(pub[-1],full[-1][:,:,ix],atol=1e-13,rtol=0)
        ref=prefix(full,I,Y,prior)
        red=prefix(pub,I,Y,pi)
        for k in (0,1,2):
            a=ref[k][:,ix]
            if k==1:a=a*(pi/prior[ix])**(1/25)
            if k==2:a=a[:,:,ix]
            assert np.max(abs(red[k]-a))<1e-10
        out=decide(pub,pi,I,Y)
        score(F,y,pub,pi,I,out)
        if j==0:
            zero=np.broadcast_to(F,(100,128,3))
            p,v=prepare(F,F,zero[:1],key)
            assert not decide(p,v,I,Y)[0].any()
        order=rng.permutation(100)
        shuffled=clusters(F,C[order],j)[0]
        for k in ['Cover','Medoid','Random','Far']:
            assert np.array_equal(bank[k],shuffled[k])
    print('PASS 16 synthetic banks, 48 guarded paths, projected state and prior, permutation, zero')
if __name__=='__main__':
    test()
