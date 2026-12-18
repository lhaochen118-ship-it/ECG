from retry import retry_inputs
from policy import prep,get,idx,settings,pd,np,panel,ProcessPoolExecutor,HERE,hashlib
from sequential import simulate
from evaluate import unit
from results import combine,stats
def cell(k):
    R,off=settings('openml')
    row,data,clock=prep('openml',k,'main',R,off)
    job=tuple(row[c] for c in idx)
    if data is None:
        z=np.zeros((R,8));h=np.full((R,24),-1,np.int32)
    else:
        (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
        if row.model in ('ET','RF') and row.kind=='up':
            F,C=get(job)
            x=retry_inputs(F,C,w,mu,eta,rho,2)
            par=[low,fr,cut,.6,.6,0.,0.,0.]
        else:
            u=w/eta+rho*q
            x=np.array([q,w,u,u,w*np.exp(pred),u,w,mu])
            par=[low,fr,cut,.25,0.,0.,1.,0.]
        z,h=simulate(d,x,clock,par,24)
    T,G,rel,bad,harm,kl,*_=z.mean(0)
    rows=[[*job,'Hybrid',G-.03*T/128,bad,harm,rel,T,hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()]]
    for v in unit(('openml',k,24,R,off)):
        if v[11] in ['Flow','UniformCoin']:
            rows.append([*job,v[11] if v[11]=='Flow' else 'CoinExact',v[-2],v[16],v[14],v[15],v[12],v[9]])
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(7) as pp:
        z=pd.DataFrame([r for v in pp.map(cell,range(1200),chunksize=3) for r in v],columns=[*idx,'arm','net','bad','harm','release','T','hash'])
    z.to_csv('prec14.csv.gz',index=False)
    a=combine(pd.read_csv('openml14.csv.gz'),'openml')
    b=pd.concat([a,z]).groupby(['task','arm']).net.mean().unstack()
    out=[]
    for tag in ['Hybrid','Flow','CoinExact']:
        out.append(stats('openml','SF',tag,b.SF-b[tag]))
    out.append(stats('openml','UniformCoin','CoinExact',b.UniformCoin-b.CoinExact))
    old=combine(__import__('historical').compare(),'top').query('panel=="validation" and arm=="SF"')
    ref=pd.read_csv('validation.csv.gz').query('arm=="Hybrid"')
    y=old.groupby('task').net.mean()-ref.groupby('task').net.mean()
    out.append(stats('validation','SF','Hybrid',y))
    s=pd.DataFrame(out,columns=pd.read_csv(HERE/'contrasts.csv').columns)
    s.to_csv(HERE/'precedent.csv',index=False)
    print(s.to_string(index=False))
