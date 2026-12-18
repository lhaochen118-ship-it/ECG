import numpy as np,pandas as pd,json
from pathlib import Path
D=Path(__file__).resolve().parent
cfg=json.loads((D/'config.json').read_text())
def family(x):
    for k,v in cfg['clusters'].items():
        if x in v:return k
    if x in ['hold41144','hold41145','hold41156','hold41158','hold41164','freshom41142']:return 'automl'
    if x in ['freshom1498','freshom1506','freshom1523']:return 'health'
    return x
def ci(y,by):
    tab=y.groupby(by).agg(['sum','size'])
    ix=np.random.default_rng(437).integers(0,len(tab),(50000,len(tab)))
    return np.quantile(tab['sum'].values[ix].sum(1)/tab['size'].values[ix].sum(1),[.025,.975])
def stat(name,tag,ref,z):
    w=int((z>1e-12).sum());l=int((z< -1e-12).sum())
    loo=(z.sum()-z)/(len(z)-1)
    return [name,tag,ref,len(z),w,len(z)-w-l,l,z.mean(),*ci(z,z.index),*ci(z,z.index.map(family)),
          z.median(),loo.min(),loo.max(),z.sort_values().iloc[:-2].mean(),z.mean()*128/.03]
columns='panel arm ref n win tie loss delta low high clow chigh median loo_min loo_max omit_best2 label_equiv'.split()
def summarize():
    cols=['net','T','gain','cost','release','bad','harm','buy','overlap','forecast_delta','gap','common_mass','margin']
    parts=[];cmp=[];loo=[]
    for ph,file in [('dev12','early16'),('dev16','mid16'),('dev24','dev16'),('ucr','paired')]:
        df=pd.read_csv(file+'.csv.gz')
        df['family']=df.task.map(family)
        assert df.groupby(['task','arm']).size().eq(36 if ph=='ucr' else 60).all()
        assert df.groupby(['task','model','regime','split']).seed.nunique().eq(1).all()
        assert np.max(abs(df.net-df.gain+df.cost))<1e-11
        assert df[df.arm=='Static'].set_index(['task','model','regime','split']).hash.equals(df[df.arm=='LegacyStep'].set_index(['task','model','regime','split']).hash)
        df['panel']=ph
        parts.append(df)
        for cost in [.03,.003]:
            if ph!='ucr' and cost!=.03:continue
            name=ph if cost==.03 else 'cheap'
            t=df.assign(u=df.gain-cost*df['T']/128).pivot_table(index='task',columns='arm',values='u')
            t['Keep']=0.
            for tag,refs in [('Adaptive',['Static','Keep','LegacyStep']),('StopAdaptive',['StopStatic','Static','Now','Adaptive','Keep']),('Static',['Keep','LegacyStep']),('StopStatic',['Now','Static'])]:
                for ref in refs:
                    delta=t[tag]-t[ref]
                    row=stat(name,tag,ref,delta)
                    row[-1]=delta.mean()*128/cost
                    cmp.append(row)
                    if name=='ucr' and tag=='Adaptive' and ref=='Static':
                        for task,v in delta.items():loo.append([task,family(task),v,(delta.sum()-v)/(len(delta)-1)])
    df=pd.concat(parts)
    for add,name in [([], 'overall'),(['model','regime'],'strata'),(['task','family'],'by_task')]:
        keys=['panel','arm']+add
        x=df.groupby(keys)[cols].mean()
        x['expected_bad_count']=df.assign(count=df.bad*df.paths).groupby(keys)['count'].sum()
        x['harm_given_bad']=x.harm/x.bad.replace(0,np.nan)
        x.to_csv(D/(name+'.csv'))
    s=pd.DataFrame(cmp,columns=columns)
    s.to_csv(D/'contrasts.csv',index=False)
    pd.DataFrame(loo,columns=['task','family','delta','loo']).to_csv(D/'leave_one_out.csv',index=False)
    print(s.query('panel=="ucr" or (ref=="Static" and arm=="Adaptive")').round(7).to_string(index=False))
if __name__=='__main__':summarize()
