"""Exploration after the holdout. Veto only if predicted NPV and opportunity are both low."""
from analysis15 import *
def screen():
    gate=pd.read_csv('gate15.csv.gz').set_index(idx)
    out=[];cells=[]
    for ph in ['hold','openml','random']:
        x=analysis(ph)
        base=x.query('arm=="Carry_IPW"').set_index(idx).sort_index()
        arms={arm:x[x.arm==arm].set_index(idx).sort_index() for arm in ['SFBet','Carry_IPW','UniformCoin','Hybrid'] if arm in set(x.arm)}
        cols=['net','T','bad','harm','release']
        if 'Hybrid' in arms:
            z=base.copy()
            is_lr=base.index.get_level_values('model')=='LR'
            z.loc[is_lr,cols]=arms['Hybrid'].loc[is_lr,cols]
            arms['LRGuard']=z
        raw=gate.loc[base.index,'raw']
        assert raw.notna().all() and base.q.notna().equals(base.gate!='Keep')
        masks={'Dual':(raw<=0)&(base.q<=.03),'Small':base.q<=.03,'Half':(raw<=0)&(base.q<=.015),
               'Wide':(raw<=0)&(base.q<=.045)}
        for name,z in arms.items():
            for tag,reject in masks.items():
                y=z[cols].mul(~reject,axis=0)
                y['skip']=reject
                y=y.groupby('task').mean()
                cells.append(y.reset_index().assign(cohort=ph,arm=name,policy=tag))
                for ref in dict.fromkeys([name,'SFBet','Hybrid','Keep']):
                    if ref not in arms and ref!='Keep':continue
                    v=y.net-(arms[ref].net.groupby('task').mean() if ref!='Keep' else 0)
                    out.append([*stats(ph,name+'_'+tag,ref,v),v.sort_values().iloc[:-2].mean(),*y.mean()])
    pd.concat(cells).to_csv(D/'screen_tasks.csv',index=False)
    df=pd.DataFrame(out,columns=[*pd.read_csv(HERE/'contrasts.csv').columns,'without_top2',*cols,'skip'])
    df.to_csv(D/'screen_tests.csv',index=False)
    print(df.query('(arm.str.startswith("LRGuard") and ref=="Hybrid") or (arm.str.startswith("Carry_IPW") and ref=="SFBet")',engine='python')[['cohort','arm','ref','win','tie','loss','delta','low','high','without_top2','skip']].to_string(index=False))
if __name__=='__main__':screen()
