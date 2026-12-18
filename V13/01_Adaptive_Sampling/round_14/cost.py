from policy import *
from results import combine,stats
arms={'Save05':.5,'Save15':1.5,'Reverse05':-.5}
def cell(arg):
    ph,i=arg
    R,off=settings(ph)
    row,data,clock=prep(ph,i,'main',R,off)
    if data is None:return []
    (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
    if q.mean()>=.015:return []
    u0=w/eta+rho*q
    out=[]
    for tag,v in arms.items():
        z0=-v*np.clip(mu/w,-1,1)
        z,h=trial(d,[q,w,u0,u0,z0,u0,z0,mu,0*w],clock,[low,fr,cut,.95,1.,0.,0.,0])
        T,g,r,b,harm,kl,*_=z.mean(0)
        out.append([ph,*[row[k] for k in idx],tag,T,g,r,b,harm,g-.03*T/128,kl,q.mean(),hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()])
    return out
def analyze(x):
    out=[];summary=[]
    for ph in ['random','openml']:
        a=combine(pd.read_csv(ph+'14.csv.gz'),ph)
        ref=a[a.arm=='UniformCoin'].set_index(idx).sort_index()
        sf=a[a.arm=='SF'].set_index(idx).sort_index()
        low=x[(x.panel==ph)&(x.arm=='Save05')].set_index(idx).index
        for tag in ['Save05','Save15','Reverse05','BaselineLow']:
            z=sf.copy()
            repl=ref.loc[low] if tag=='BaselineLow' else x[(x.panel==ph)&(x.arm==tag)].set_index(idx)
            assert set(repl.index)==set(low)
            cols=['net','T','bad','harm','gain','release']
            z.loc[repl.index,cols]=repl[cols].values
            delta=z.net-ref.net
            y=delta.groupby('task').mean()
            summary.append([*stats(ph,tag,'UniformCoin',y),*list(z[cols].mean()),(z['T']-ref['T']).mean(),len(low)])
            out.append(z[cols].assign(delta=delta).groupby('task').mean().reset_index().assign(cohort=ph,arm=tag))
    pd.concat(out).to_csv(HERE/'cost_tasks.csv',index=False)
    r=pd.DataFrame(summary,columns=['panel','arm','ref','n','win','tie','loss','delta','low','high','clow','chigh','median','loo_min','loo_max','labels_equiv','net','T','bad','harm','gain','release','delta_T','changed_cells'])
    r.to_csv(HERE/'cost_summary.csv',index=False)
    print(r[['panel','arm','win','tie','loss','delta','low','high','delta_T','changed_cells']].to_string(index=False))
if __name__=='__main__':
    tasks=[(ph,i) for ph in ['random','openml'] for i in range(len(panel(ph)[0]))]
    with ProcessPoolExecutor(7) as pp:rows=[r for x in pp.map(cell,tasks,chunksize=4) for r in x]
    x=pd.DataFrame(rows,columns=['panel',*idx,'arm','T','gain','release','bad','harm','net','kl','q','hash'])
    x.to_csv('cost14.csv.gz',index=False)
    analyze(x)
