from experiment import fields,root,save
import numpy as np,pandas as pd
from pathlib import Path
idx=fields+['arm']
metrics=['T','release','gain','net','bad','harm','margin','gap']
def historic():
    tables=[]
    for panel in ['results','validation']:
        for f,names in [('results',{'Grid':'Grid','Full':'Full'}),('retry',{'0_MeanMax':'MeanMax','0.5_Plus0.5Max':'AnchorMax'}),('extra',{'AGridMax':'AGridMax'})]:
            d=pd.read_csv(root/panel/(f+'.csv.gz')).query('R==8 and K in [20,50,100]')
            d=d[d.arm.isin(names)].copy()
            d['arm']=d.arm.map(names)
            tables.append(d.assign(panel=panel).rename(columns=dict(labels='T',surplus='margin'))[idx+metrics])
    result=pd.concat(tables)
    for panel in ('results','validation'):
        saved=pd.read_csv(root/panel/'summary.csv').query('side=="top" and K==100 and arm=="0.5_Plus0.5Max"').net.item()
        assert abs(saved-result.query('panel==@panel and side=="top" and K==100 and arm=="AnchorMax"').net.mean())<1e-12
    return result

def boot(a):
    x=a.to_numpy()
    q=np.random.default_rng(437).choice(x,(50000,len(x))).mean(1)
    return np.percentile(q,[2.5,97.5])
def cluster(s):
    if s.startswith('winequality'):return 'wine'
    if s in ('pendigits','optdigits'):return 'digits'
    if s.startswith("analcatdata"):return "analcatdata"
    return s
def summ():
    paths=pd.concat([pd.read_csv(f) for f in sorted(Path('.').glob('*_paired.csv.gz'))])
    assert not paths.duplicated(idx+['path']).any()
    counts=paths.groupby(idx).size().reset_index(name='R')
    assert (counts.R==8+24*(counts.panel=='external')).all()
    same=paths[~paths.arm.str.contains('Audit|Reaudit|MeanMax')]
    assert (same.idx==same.anchor_idx).all()
    assert abs(paths.net-paths.gain+paths.cost).max()<1e-11
    assert (paths.query('gate==0').net==0).all()
    assert (paths.query('arm=="CoverMax"').channels<=paths.query('arm=="CoverMax"').K/4).all()
    paths['wall_ms']=paths.design_ms+paths.prefix_ms+paths.solver_ms
    profile=paths.query('gate>0').groupby(['K','side','arm'])[['overlap','position','channels','design_ms','prefix_ms','solver_ms','wall_ms','gap']].mean()
    save(profile.reset_index(),'profile.csv')
    new=paths.groupby(idx)[metrics].mean().reset_index()
    old=historic()
    if Path('external_controls.csv.gz').exists():
        old=pd.concat([old,pd.read_csv('external_controls.csv.gz')[idx+metrics]])
    z=new.query('arm=="CoverMax"').copy()
    z[metrics]=0
    z.arm='Keep'
    cells=pd.concat([old,new,z])
    assert not cells.duplicated(idx).any()
    assert (cells.groupby(['panel','K','side','task','arm']).size()==12).all()
    cells['net_low']=cells.gain-.003*cells['T']/128
    cells['events']=np.rint(cells.bad*(8+24*(cells.panel=='external'))).astype(int)
    group=['panel','side','K']
    obs=metrics+['net_low']
    task=cells.groupby(group+['task','arm'])[obs].mean().reset_index()
    save(task,'by_task.csv')
    save(cells.groupby(group+['kind','inc','arm'])[obs].mean().reset_index(),'strata.csv')
    overall=cells.groupby(group+['arm'])[obs].mean()
    overall['events']=cells.groupby(group+['arm']).events.sum()
    overall['conditional_harm']=overall.harm/overall.bad.replace(0,np.nan)
    overall['paths']=cells.groupby(group+['arm']).size()*8
    overall['paths']=overall['paths']*np.where(overall.index.get_level_values(0)=='external',4,1)
    save(overall.reset_index(),'overall.csv')
    loo=[]
    tests=[]
    for key,d in task.groupby(group):
        table=d.pivot(index='task',columns='arm',values='net')
        assert not table.isna().any().any()
        for a in table.columns:
            for b in ('AnchorMax','MeanMax','RandomMax','Keep','CoverMax','FamilyMax','BaseMax'):
                if a==b or b not in table:continue
                delta=table[a]-table[b]
                omit=(delta.sum()-delta)/(len(delta)-1)
                if b in ['AnchorMax','MeanMax','Keep']:
                    loo.extend([(*key,a,b,name,mu) for name,mu in omit.items()])
                w=(delta>1e-10).sum()
                l=(delta< -1e-10).sum()
                tests.append([*key,a,b,delta.mean(),*boot(delta),w,len(delta)-w-l,l,delta.median(),omit.min(),omit.max(),*boot(delta.groupby(cluster).mean())])
    save(pd.DataFrame(tests,columns=group+'A B delta lo hi win tie loss median loo_min loo_max family_lo family_hi'.split()),'contrasts.csv')
    save(pd.DataFrame(loo,columns=group+['A','B','omit','delta']),'leave_one_out.csv.gz')
    print('paths new arms',len(paths),'distinct panel-cells',len(paths[fields].drop_duplicates()),'max gap',paths.gap.max())
if __name__=='__main__':summ()
