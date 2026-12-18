"""External synthetic stress. Full public design w=1, stake=.85, rho=0, open gate.
Independent direct calculation in binary scalar coordinates. Counts integrated exactly, conditional orders sampled.
"""
import os,sys
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from pathlib import Path
from math import comb
import csv
from solve import solve,state,evaluate,dot,mv
def cell(m,r,a,b,arm):
    # m copies of A and one B. A acts only in first stratum, B only in second.
    n,t=128,24
    sizes=np.array([n-r,r])
    # labels all favor B, all oppose A. a,b are shifts of P(class 1).
    A=np.array([a,0.])
    B=np.array([0.,b])
    M=(m*A+B)/(m+1)
    models={'mean':[M],'omitB':[M,A],'uniform2':[M,A,B],'groupedK':[M,A,B]}
    pi={'mean':[1.],'omitB':[.5,.5],'uniform2':[.5,.25,.25],'groupedK':[.5,.5*m/(m+1),.5/(m+1)]}
    V=np.array(models[arm]).T
    q=V**2
    gain=V*np.array([[-1.],[1.]])-q
    # capital depends on order via suffix. Use proportional draws from strata via uniform clocks.
    # Fix counts, average 16 conditional orders, integrate count probabilities analytically.
    k=np.repeat(np.arange(max(0,t-sizes[0]),min(t,r)+1),16)
    prob=np.array([comb(r,i)*comb(n-r,t-i)/comb(n,t)/16 for i in k])
    assert abs(prob.sum()-1)<1e-12
    rng=np.random.default_rng(142100+r)
    I=(rng.random((len(k),t)).argsort(1)<k[:,None]).astype(int)
    d=gain[I]
    base=(n-np.arange(t))[None,:,None]/.85
    den=base+d[:,::-1].cumsum(1)[:,::-1]
    logw=(np.log1p(.85*d)-np.log(den/base)).sum(1)
    z=1/(1/den).sum(1)
    rem=sizes-np.stack([t-k,k],1)
    gram=np.einsum('ri,ij,ik->rjk',rem,V,V)
    S=state(logw,z,rem@q,gram,t,np.array(pi[arm]))
    x,h,gap=solve(S,100)
    x=x*(h>1e-9)[:,None]
    G=(dot(x,rem@(q+gain))-dot(x,mv(gram,x)))/n
    ell=evaluate(S,x)/n
    live=x.sum(1)>0
    true=sizes@gain-(d.cumsum(1)-d)
    W=(((1+.85*d)/(1+true/base)).prod(1))@pi[arm]
    assert np.all((live&(G<=ell))<=.01*W+1e-9)
    assert np.all(ell-G<=.00005*W+1e-9)
    return [m,r,a,b,arm,1+min(m*(n-r)*a*a,r*b*b)/max(m*(n-r)*a*a,r*b*b),
            prob@G-.03*t/n,prob@ell,prob@live,prob@(live&(G<=1e-12)),prob@np.maximum(-G,0),gap.max()/n]
if __name__=='__main__':
    part=int(sys.argv[1])
    rows=[]
    for r in ([64] if part<0 else range(8+part*4,125,8)):
        for m in ([99] if part<0 else [5,24,99,999]):
            for a,b in [(.45,.45),(.1,.45),(.45,.2)]:
                for arm in ('mean','omitB','uniform2','groupedK'):
                    rows.append(cell(m,r,a,b,arm))
    with (Path(os.getenv('RV1_OUT','.'))/f'stress{part}.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('copies rare_rows a b arm stable_rank net L release bad harm gap'.split())
        w.writerows(rows)
    print(len(rows))
