"""Terminal mechanism probe on fresh calibration prefixes with fixed s=low."""
from value15 import *
from pair_eval import build
from signed15 import solve
from study import paths,BASELINE
def probe(k):
    row,data,clock=prep('cal',k,'main',24,1502)
    if data is None:return []
    key=tuple(row[j] for j in idx)
    F,C,y,_=get(key,True)
    (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
    delta=geometry(F,C)[0]
    pr=forecasts('cal')[str(k)]
    z,h=paths(data,clock,BASELINE)
    rec=[]
    for ix in np.flatnonzero(z[:,0]>=24):
        a=h[ix,:22]
        rem=np.setdiff1d(np.arange(128),a)
        i,j=[rem[2*(np.searchsorted(rem,b)//2)+np.arange(2)] for b in h[ix,22:24]]
        pi,cap,*_=build(delta,q,w,eta,rho,low,a[None],d[a][None],rem[None],i[None],j[None])
        pi=pi[0];cap=cap[0]
        def pay(x):
            t=x+(1-low)*q
            return low*(t[rem].sum()-t[i,None]-t[j][None,:])/128
        prior=pr[i][:,:,None,None]*pr[j][None,None,:,:]
        H=prior*pay(mu)[:,None,:,None]
        ii,jj=np.indices((2,2))
        def value(x):
            mass=np.minimum(x[ii,y[i][:,None],jj],cap[ii,y[i][:,None],jj,y[j][None,:]])
            return (mass*pay(d)).sum()
        baseline=np.broadcast_to(pi[:,None,:],cap.shape[:-1])
        for safe in (False,True):
            opt,val=solve(pi,cap,H,safe)
            ref,_=solve(pi,cap,prior,safe)
            gap=val-(H*np.minimum(cap,ref[...,None])).sum()
            assert gap>=-1e-10
            rec.append([*key,ix,safe,gap,value(opt)-value(ref),value(opt)-value(baseline),
                        int(H.min()<0),hashlib.sha256(h[ix,:24].astype('<i2').tobytes()).hexdigest()])
    return rec
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pp:
        a=pd.DataFrame([r for v in pp.map(probe,range(len(panel('cal')[0])),chunksize=2) for r in v],
             columns=[*idx,'path','protected','forecast_gap','versus_release','versus_reference','negative','hash'])
    a.to_csv('blocks15.csv.gz',index=False)
    print(a.groupby('protected')[['forecast_gap','versus_release','versus_reference','negative']].mean(),len(a))
