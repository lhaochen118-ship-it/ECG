"""Audit and shrink the two exploratory variance proxies after their losses."""
from value15 import *
from results import stats
def check(k):
    row,data,cl=prep('hold',k,'main',512,15003)
    if data is None:return []
    job=tuple(row[c] for c in idx)
    (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
    F,C,y,_=get(job,True)
    delta=geometry(F,C)[0]
    r=forecasts('hold')[str(k)]
    q,u0,arms,lr=design(F,C,w,eta,rho,low,r,pred)
    (u,s),(v,t),live=arms['Strong']
    if row.kind!='up' or row.model=='LR':live=0.
    s,t=scores('Carry',q,w,mu,low,s,t,pred)
    out=[]
    for name,m in [('Residual',-(delta*r).sum(1)),('RMS',.5*(u+v))]:
        sig=np.sqrt((((delta+m[:,None])**2)*r).sum(1))
        z2=(r*delta**2).sum(1)+2*m*(r*delta).sum(1)+m**2
        assert np.max(abs(sig**2-z2))<1e-10
        rates=np.maximum(1e-14,sig)
        # Cauchy inequality for the inverse-probability second moment.
        m2=(sig**2/(rates/rates.sum())).sum()
        assert m2<=(sig**2/(w/w.sum())).sum()+1e-9
        a=np.clip(np.log(rates/w),-1,1)
        x=[q,w,u0,u,.95*s+.05*a,v,.95*t+.05*a,mu,lr[np.arange(128),y]]
        z=np.zeros((512,8));h=np.full((512,24),-1,np.int32)
        assert adjust(512,24,np.vstack([d,x]),cl,np.array([low,fr,cut,.95,1.,live,0.,0.]),z,h)==0
        T,G,rel,bad,harm,kl,*_=z.mean(0)
        out.append([*job,name+'05',G-.03*T/128,T,rel,bad,harm,kl,hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()])
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(7) as pp:
        rows=[r for v in pp.map(check,range(1200),chunksize=4) for r in v]
    a=pd.DataFrame(rows,columns=[*idx,'arm','net','T','release','bad','harm','kl','hash'])
    a.to_csv('variance15.csv.gz',index=False)
    old=pd.read_csv('paired.csv.gz')
    y=old.pivot(index=idx,columns='arm',values='net')
    b=a.pivot(index=idx,columns='arm',values='net')
    assert set(b.index)==set(old.query('gate!="Keep"').set_index(idx).index)
    y=y.join(b.fillna(0)).fillna(0).groupby('task').mean()
    out=[stats('hold',tag,ref,y[tag]-y[ref]) for tag in b.columns for ref in ['SFBet','Carry_IPW',tag[:-2]+'_IPW']]
    res=pd.DataFrame(out,columns=pd.read_csv(HERE/'contrasts.csv').columns)
    res.to_csv(D/'variance.csv',index=False)
    print(res[['arm','ref','win','tie','loss','delta','low','high']].to_string(index=False))
