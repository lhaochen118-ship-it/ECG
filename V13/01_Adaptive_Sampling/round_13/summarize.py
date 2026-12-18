import pandas as pd, numpy as np
from pathlib import Path
import sys
from scipy.stats import binomtest
base=Path(__file__).parent
def read(file):
    a=pd.read_csv(file+'.csv.gz')
    a['cohort']=np.where(a.panel.isin(['extra','validation']),a.panel,'dev')
    assert not a.duplicated(['task','model','kind','split','arm','budget']).any()
    assert np.max(abs(a.gain-a.cost-a.net))<1e-12
    assert a.groupby(['task','arm','budget']).size().eq(60).all()
    return a
def family(t):
    for name,ts in {'health':[15,45,161,193,225,329,519,529,544,96,212,373],'economy':[27,350,563,222,292,468,365],
          'physics':[159,372,471,162,165,148,294,601],'crops':[545,602],'other':[78,110,327,1],'education':[320,697],'synthetic':[12,22,70,107,158]}.items():
        if t in ['uci'+str(i) for i in ts]:return name
    for g in [['optdigits','pendigits'],['ecoli','yeast'],['adult-all','german','cmc']]:
        if t in g:return g[0]
    return t
def limits(y):
    rng=np.random.default_rng(437)
    return np.quantile(rng.choice(y,(50000,len(y))).mean(1),[.025,.975])
def summarize(files):
    a=pd.concat([read(p) for p in files],ignore_index=True)
    assert not a.duplicated(['task','model','kind','split','arm','budget']).any()
    cols=['net','gain','T','bad','harm','release','excess','residual','common','tv','kl']
    a['family']=a.task.map(family)
    keys=['cohort','budget','arm']
    for name,more in [('by_task',['task','family']),('strata',['model','kind']),('overall',[])]:
        t=a.groupby(keys+more)[cols].mean()
        t['harm_given_bad']=t.harm/t.bad.replace(0,np.nan)
        t['expected_bad_count']=a.groupby(keys+more).paths.sum()*t.bad
        t.to_csv(base/(name+'.csv'))
    t=a.groupby(keys+['task','family'])[cols].mean().reset_index()
    out=[];loo=[]
    for (ph,T),group in t.groupby(['cohort','budget']):
        ref=group.query('arm=="UniformCoin"').set_index('task').sort_index()
        for arm,z in group.groupby('arm'):
            if arm=='UniformCoin':continue
            z=z.set_index('task').sort_index()
            assert len(z)==20 and z.index.equals(ref.index)
            x=z.net-ref.net
            lo,hi=limits(x.values)
            fam=z.family
            ids=pd.unique(fam)
            rng=np.random.default_rng(437)
            ix=rng.integers(0,len(ids),size=(50000,len(ids)))
            tmp=x.groupby(fam).agg(['sum','size']).loc[ids]
            flo,fhi=np.quantile(tmp['sum'].values[ix].sum(1)/tmp['size'].values[ix].sum(1),[.025,.975])
            l=(x.sum()-x)/(len(x)-1)
            w=(x>1e-12).sum();loss=(x< -1e-12).sum()
            out.append([ph,T,arm,w,len(x)-w-loss,loss,x.mean(),lo,hi,x.median(),x.mean()*128/.03,
                        l.min(),l.max(),flo,fhi,(z.bad-ref.bad).mean(),(z.harm-ref.harm).mean(),
                        (z.net>1e-12).sum(),(z.net< -1e-12).sum(),binomtest(w,w+loss).pvalue if w+loss else 1.])
            loo.extend([[ph,T,arm,k,v] for k,v in l.items()])
    pd.DataFrame(loo,columns=keys+['omitted','delta']).to_csv(base/'leave_one_out.csv',index=False)
    f=pd.DataFrame(out,columns=keys+['win','tie','loss','delta','lo','hi','median','labels_equiv','loo_min','loo_max',
                            'cluster_lo','cluster_hi','bad_delta','harm_delta','positive_U','negative_U','sign_p_descriptive'])
    f.to_csv(base/'contrasts.csv',index=False)
    print(f.query('budget==24 and arm=="Flow"').to_string(index=False))
if __name__=='__main__':summarize(sys.argv[1:])
