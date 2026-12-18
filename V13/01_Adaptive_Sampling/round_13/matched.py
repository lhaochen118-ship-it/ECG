"""Exploratory grid. Score only new tree-up cells, reuse all unchanged paths."""
from sequential import *
from summarize import limits
import json
from pathlib import Path
dest=Path(__file__).parent
def new_cells(arg):
    ph,i=arg
    offset={'extra':131313,'validation':141414}.get(ph,120120)
    R=512 if ph=='validation' else 256
    row,data,clock=prep(ph,i,'main',R,offset)
    if row.model=='LR' or row.kind=='peer' or data is None:return []
    job=tuple(row[k] for k in idx)
    (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
    F,C=get(job)
    delta,q,b=geometry(F,C)
    u0=w/eta+rho*q
    r=C**2
    r/=r.sum(1,keepdims=True)
    u,g,g0,_=solve(delta,r,b,u0)
    def matched(s,history):
        v=u0+s*(u-u0)
        geom=np.exp((r*np.log(v[:,None]+delta)).sum(1))
        if history:
            # V12 cached forecast estimates log((d+u0)/(w/eta)).
            geom=geom/g0*(w/eta)*np.exp(pred)
        return v,geom
    def policies():
        if ph=='validation':yield 'Prior',u0,w*np.exp(pred),.25,1.
        for s in [.15,.35,.6]:
            for hist in [False,True]:
                v,m=matched(s,hist)
                yield ('Corrected' if hist else 'Matched')+str(int(100*s)),v,m,.95,0.
            # Matched rescaling: at s=0 the law is exactly pi.
            v,m=matched(s,False)
            yield 'Relative'+str(int(100*s)),v,w*m/g0,.95,0.
    records=[]
    for name,v,rate,mix,tilt in policies():
        x=np.array([q,w,u0,v,rate,u0,w,mu])
        z,h=simulate(d,x,clock,[low,fr,cut,mix,1.,0,tilt,0],24)
        t,gain,rel,bad,harm,kl0,*_=z.mean(0)
        records.append([ph,*job,name,t,gain,rel,bad,harm,kl0,gain-.03*t/N,
                        hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()])
    return records
if __name__=='__main__':
    tasks=[(ph,i) for ph in ['legacy','new','extra','validation'] for i in range(len(panel(ph)[0]))]
    with ProcessPoolExecutor(7) as pp:rows=[r for v in pp.map(new_cells,tasks,chunksize=3) for r in v]
    raw=pd.DataFrame(rows,columns=['panel',*idx,'arm','T','gain','release','bad','harm','kl','net','history_hash'])
    raw.to_csv('matched.csv.gz',index=False)
    old=pd.read_csv('retry.csv.gz').query('arm=="Prior"')
    val=pd.read_csv('validation.csv.gz')
    prior=pd.concat([old,val.query('arm=="Hybrid"')]).set_index(idx)
    controls=pd.concat([val,pd.read_csv('dev.csv.gz'),pd.read_csv('extra.csv.gz')])
    ref=controls.query('budget==24 and arm=="UniformCoin"').set_index(idx)
    assert len(ref)==len(prior)==3600 and ref.index.is_unique
    mask=(prior.index.get_level_values('kind')=='up')&(prior.index.get_level_values('model')!='LR')&(prior.gate!='Keep')
    out=[];cells=[]
    for name,updates in raw.groupby('arm'):
        x=prior[['panel','net','bad','harm','T']].copy()
        z=updates.set_index(idx)
        expected=mask if name!='Prior' else mask&(prior.panel=='validation')
        assert set(z.index)==set(prior.index[expected]) and z.index.is_unique
        x.update(z)
        x['diff']=x.net-ref.net
        x['group']=x.panel.replace({'legacy':'dev','new':'dev'})
        cells.append(x.reset_index().assign(arm=name))
        for group,part in x.groupby('group'):
            b=part.groupby('task').mean(numeric_only=True)
            assert len(b)==20
            y=b['diff']
            out.append([group,name,(y>1e-12).sum(),(y< -1e-12).sum(),y.mean(),*limits(y.values),y.median(),
                        b.net.mean(),b.bad.mean(),b.harm.mean(),b['T'].mean()])
    pd.concat(cells).groupby(['group','task','arm'])[['net','diff','bad','harm','T']].mean().to_csv(dest/'matched_tasks.csv')
    f=pd.DataFrame(out,columns=['cohort','arm','win','loss','delta','lo','hi','median','net','bad','harm','labels'])
    f.to_csv(dest/'matched_summary.csv',index=False)
    print(f.pivot(index='arm',columns='cohort',values='delta').to_string())
