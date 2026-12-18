"""Reuse V13 and W1 estimates for unchanged cells."""
from policy import *
def retry_cell(k):
    ph='random'
    R,offset=settings(ph)
    row,data,clock=prep(ph,k,'main',R,offset)
    if data is None:return None
    job=tuple(row[c] for c in idx)
    F,C,y,_=get(job,True)
    (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
    q,u0,arms,l=design(F,C,w,eta,rho,low,forecasts(ph)[str(k)],pred)
    (u,s),(v,t),live=choose_design(arms,'Strong',u0)['Selected']
    if not (row.model in ('ET','RF') and row.kind=='up'): live=0.
    a=w.sum()**2/(128*(w@w))
    z,h=trial(d,[q,w,u0,u0+a*(u-u0),a*s,u0+a*(v-u0),a*t,mu,l[np.arange(128),y]],
              clock,[low,fr,cut,.95,1.,live,0.,0])
    T,g,rel,bad,harm,kl,*_=z.mean(0)
    return [ph,*job,row.main,R,offset,'ESS',T,g,rel,bad,harm,kl,.03*T/128,g-.03*T/128,
        hashlib.sha256(h.astype('<i2').tobytes()).hexdigest(),a,q.mean()]
if __name__=='__main__':
    with ProcessPoolExecutor(7) as pp:rows=[r for r in pp.map(retry_cell,range(2400),chunksize=4) if r]
    pd.DataFrame(rows,columns=['panel',*idx,'gate','reps','offset','arm','T','gain','release','bad','harm','kl','cost','net','hash','ess','q']).to_csv('stress14.csv.gz',index=False)
